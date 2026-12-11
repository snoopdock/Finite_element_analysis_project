"""R4c.2c.2: genesis-to-terminal checkpoint coverage, test-only.

All users of the coordinator are cooperative protected fixture actors. The
raw pilot is still callable and a separately protected anchor is a premise.
Fork experiments qualify Linux/POSIX process exit, not Windows or power loss.
"""
from itertools import product
import json
import multiprocessing
import os
import sqlite3
from unittest.mock import patch

import pytest

import oi10_r3d5_installed_probe as probe
import test_oi10_r4c2a_sqlite_journal as pilot
import test_oi10_r4c2b1_envelope_journal_admission as bound
import test_oi10_r4c2b2_terminal_evidence as terminal
import test_oi10_r4c2c1_checkpoint_intent as cp
from audit_engine.semantic_audit.evolution.replay import ReplaySelectionMode
from audit_engine.semantic_audit.integration import envelope_route_assessment as route


need=pilot.need


class FullCheckpoint(cp.Checkpoint):
    @classmethod
    def provision(cls,path,journal,expected_head):
        s=journal.read(expected_head=expected_head)
        need(s["sequence"]==1 and not s["operations"] and s["revision"]==0
             and s["epoch"]==0,"genesis_enrollment")
        # Superclass independently compares the exact head under writer lock.
        return super().provision(path,journal,expected_head)

    def admit(self,kind,args,raw,signature,*,expected_head,owner=None,fence=None,cut=None):
        need(kind in ("approve","reserve","start"),"admission_kind")

        def event(s):
            # Reconstruct inside the journal/anchor locks. No journal read
            # or nested transaction inside this function.
            a=pilot.approval_value(self.journal.c,raw,signature)
            binding=bound.checked_binding(args,bytes.fromhex(a["binding"]))
            bound.check_account(self.journal,s,a,binding,start=kind=="start")
            if kind=="approve":
                fields=dict(raw=raw.hex(),signature=signature)
            else:
                need(pilot.ident(owner),"owner_shape")
                fields=dict(operation=a["operation"],raw=raw.hex(),owner=owner)
                if kind=="start":
                    fields["fence"]=fence
            return dict(kind=kind,at=cp.time_ns(),**fields)

        return self._commit_event(event,expected_head=expected_head,cut=cut)

    def supervise(self,kind,*,expected_head,operation=None,expected_epoch=None):
        """Fixture-only supervisor role; not caller authentication."""
        need(kind in ("revoke","expire","rotate","recover"),"supervisor_kind")
        if kind in ("revoke","expire"):
            need(pilot.ident(operation) and expected_epoch is None,"supervisor_fields")
            fields=dict(operation=operation)
        elif kind=="rotate":
            need(operation is None and pilot.integer(expected_epoch),"supervisor_fields")
            fields=dict(expected_epoch=expected_epoch)
        else:
            need(operation is None and expected_epoch is None,"supervisor_fields")
            fields={}

        def event(s):
            if kind=="recover" and not any(
                    o["phase"] in pilot.PENDING for o in s["operations"].values()):
                return None
            return dict(kind=kind,at=cp.time_ns(),**fields)

        return self._commit_event(event,expected_head=expected_head)


def setup(tmp_path,*pos,**kw):
    j,args,p=bound.setup(tmp_path,*pos,**kw)
    j=terminal.TerminalJournal(j.c)
    s=j.read()
    a=FullCheckpoint.provision(tmp_path/"anchor.sqlite",j,s["head"])
    raw,sig=bound.issue(j,args)
    return a,j,args,p,s,raw,sig


def admit(a,kind,args,raw,sig,s,**kw):
    with bound.admission.no_execution(), patch.object(bound.life,"execute_envelope_lifecycle",
            side_effect=AssertionError("unexpected lifecycle")) as invoke:
        t=a.admit(kind,args,raw,sig,expected_head=s["head"],**kw)
        assert invoke.call_count==0
    return t


def assert_settled(a,s):
    assert a.anchor()==(s["sequence"],s["head"],None,None)
    assert a.recover()==s
    assert a.journal.read(expected_head=s["head"])==s


def to_phase(a,args,raw,sig,s,phase):
    s=admit(a,"approve",args,raw,sig,s)
    assert_settled(a,s)
    if phase in ("reserved","started"):
        s=admit(a,"reserve",args,raw,sig,s,owner="worker-a")
        assert_settled(a,s)
    if phase=="started":
        s=admit(a,"start",args,raw,sig,s,owner="worker-a",fence=1)
        assert_settled(a,s)
    return s


@pytest.mark.parametrize("mode,backend",list(product(probe.MODES,probe.BACKENDS)))
def test_full_chain(mode,backend,tmp_path,record_testsuite_property):
    a,j,args,p,s,raw,sig=setup(tmp_path,mode,backend,"order",
                              ReplaySelectionMode.OBSERVATION_SEMANTICS)
    heads=[s["head"]]
    for kind,fields,balances in (
            ("approve",{},(2,2,0)),("reserve",{"owner":"worker-a"},(1,1,1)),
            ("start",{"owner":"worker-a","fence":1},(1,1,1))):
        s=admit(a,kind,args,raw,sig,s,**fields)
        assert_settled(a,s)
        assert pilot.balances(s)==balances
        heads.append(s["head"])
    evidence,counts=terminal.observe(j,args,p,s)
    statement,signature=terminal.checked_proof(j,s,evidence,counts)
    t=a.complete(statement,signature,evidence,expected_head=s["head"])
    assert_settled(a,t)
    heads.append(t["head"])
    assert len(set(heads))==5 and t["sequence"]==5
    assert t["operations"]["op-a"]["phase"]=="terminal_recorded"
    assert t["operations"]["op-a"]["terminal_evidence"]==evidence.hex()
    assert pilot.balances(t)==(1,1,1)
    assert not t["execution_authorized"] and not t["publication_authorized"]
    with pytest.raises(pilot.JournalError,match="genesis_enrollment"):
        FullCheckpoint.provision(tmp_path/"second.sqlite",j,t["head"])
    assert not (tmp_path/"second.sqlite").exists()
    record_testsuite_property("oi10_r4c2c2_chain_"+mode+"_"+backend,json.dumps(dict(
        heads=heads,counts=counts,balances=pilot.balances(t),
        unresolved=json.loads(evidence)["unresolved_artifact_ids"],sequence=t["sequence"])))


@pytest.mark.parametrize("fault",["signature","checkpoint","budget","review"])
def test_invalid_approval_never_prepares(fault,tmp_path):
    a,j,args,p,s,raw,sig=setup(tmp_path)
    if fault=="signature":
        sig="0"*64
    elif fault=="checkpoint":
        with pytest.raises(pilot.JournalError,match="checkpoint_mismatch"):
            a.admit("approve",args,raw,sig,expected_head="0"*64)
        assert_settled(a,s)
        return
    elif fault=="budget":
        args=dict(args,remaining_cost=1)
    else:
        args=dict(args,route="ENVELOPE_REVIEW")
    with pytest.raises((pilot.JournalError,route.EnvelopeRouteError)):
        admit(a,"approve",args,raw,sig,s)
    assert_settled(a,s)


@pytest.mark.parametrize("phase",["approved","reserved","started"])
@pytest.mark.parametrize("kind",["revoke","expire"])
def test_supervisor_disposition(kind,phase,tmp_path,monkeypatch):
    a,j,args,p,s,raw,sig=setup(tmp_path)
    s=to_phase(a,args,raw,sig,s,phase)
    if kind=="expire":
        # Use the exact retained deadline, not a sleep or wall-clock race.
        monkeypatch.setattr(cp,"time_ns",lambda:s["operations"]["op-a"]["expires_ns"])
    t=a.supervise(kind,operation="op-a",expected_head=s["head"])
    assert_settled(a,t)
    expected=({"revoke":"revoked","expire":"expired"}[kind] if phase=="approved"
              else "abandoned" if phase=="reserved" else "uncertain")
    assert t["operations"]["op-a"]["phase"]==expected
    assert pilot.balances(t)==pilot.balances(s)
    assert t["sequence"]==s["sequence"]+1
    assert t["operations"]["op-a"]["raw"]==raw.hex()


@pytest.mark.parametrize("phase",["reserved","started"])
@pytest.mark.parametrize("kind",["rotate","recover"])
def test_epoch_and_recovery(kind,phase,tmp_path):
    a,j,args,p,s,raw,sig=setup(tmp_path)
    s=to_phase(a,args,raw,sig,s,phase)
    kwargs={"expected_epoch":0} if kind=="rotate" else {}
    t=a.supervise(kind,expected_head=s["head"],**kwargs)
    assert_settled(a,t)
    assert t["operations"]["op-a"]["phase"]==(
        "abandoned" if kind=="rotate" and phase=="reserved" else "uncertain")
    assert t["epoch"]==(1 if kind=="rotate" else 0)
    assert pilot.balances(t)==pilot.balances(s)==(1,1,1)
    assert t["sequence"]==s["sequence"]+1
    assert a.supervise("recover",expected_head=t["head"])==t
    assert_settled(a,t)


def test_noop_recovery_and_enrollment(tmp_path):
    a,j,args,p,s,raw,sig=setup(tmp_path)
    assert a.supervise("recover",expected_head=s["head"])==s
    assert_settled(a,s)
    with pytest.raises(pilot.JournalError,match="checkpoint_provision"):
        FullCheckpoint.provision(a.path,j,s["head"])
    with pytest.raises(pilot.JournalError,match="supervisor_kind"):
        a.supervise("reserve",expected_head=s["head"])
    with pytest.raises(pilot.JournalError,match="admission_kind"):
        a.admit("terminal",args,raw,sig,expected_head=s["head"])
    assert_settled(a,s)


def reserve_worker(a,args,raw,sig,head,cut,owner):
    # This fixture runs in a forked process without inherited open SQLite
    # connections. No verifier call; approval binding is rebuilt in child.
    try:
        a.admit("reserve",args,raw,sig,expected_head=head,owner=owner,cut=cut)
    except pilot.JournalError as exc:
        if str(exc) in ("checkpoint_pending","checkpoint_mismatch"):
            os._exit(74)
        raise


def spawn(a,args,raw,sig,s,cut,owner="worker-a"):
    p=multiprocessing.get_context("fork").Process(target=reserve_worker,
             args=(a,args,raw,sig,s["head"],cut,owner))
    p.start()
    return p


def join_all(children):
    try:
        for p in children:
            p.join(20)
            assert not p.is_alive(),"process timeout"
        return [p.exitcode for p in children]
    finally:
        for p in children:
            if p.is_alive():
                p.kill()
                p.join(5)


@pytest.mark.parametrize("cut",["before_intent","after_intent","after_insert",
                                "after_journal_commit","after_anchor_commit"])
def test_reservation_crash(cut,tmp_path,record_testsuite_property):
    a,j,args,p,s,raw,sig=setup(tmp_path)
    s=to_phase(a,args,raw,sig,s,"approved")
    assert join_all([spawn(a,args,raw,sig,s,cut)])==[73]
    fresh=FullCheckpoint(a.path,terminal.TerminalJournal(j.c))
    before=fresh.anchor()
    if cut=="before_intent":
        assert fresh.recover()==s
        assert_settled(fresh,s)
        outcome="unchanged"
    elif cut in ("after_intent","after_insert"):
        assert before[:2]==(2,s["head"]) and before[2]==3
        assert j.read()==s  # diagnostic only, never available credit
        with pytest.raises(pilot.JournalError,match="checkpoint_in_doubt"):
            fresh.recover()
        with pytest.raises(pilot.JournalError,match="checkpoint_pending"):
            admit(fresh,"reserve",args,raw,sig,s,owner="worker-b")
        with pytest.raises(pilot.JournalError,match="checkpoint_pending"):
            fresh.supervise("recover",expected_head=s["head"])
        assert fresh.anchor()==before
        outcome="frozen_in_doubt"
    else:
        t=fresh.recover()
        assert t["operations"]["op-a"]["phase"]=="reserved"
        assert pilot.balances(t)==(1,1,1)
        assert t["sequence"]==3
        assert_settled(fresh,t)
        with pytest.raises(pilot.JournalError,match="checkpoint_mismatch"):
            admit(fresh,"reserve",args,raw,sig,s,owner="worker-b")
        outcome="settled"
    record_testsuite_property("oi10_r4c2c2_reserve_"+cut,json.dumps(dict(
        outcome=outcome,anchor_before=list(before),anchor_after=list(fresh.anchor()),
        diagnostic_balances=pilot.balances(j.read()),exit=73)))


def test_uncoordinated_write_refused(tmp_path):
    a,j,args,p,s,raw,sig=setup(tmp_path)
    s=to_phase(a,args,raw,sig,s,"approved")
    uncoordinated=j.reserve("op-a",raw,"worker-a")
    assert uncoordinated["sequence"]==3
    with pytest.raises(pilot.JournalError,match="checkpoint_divergence"):
        a.recover()
    with pytest.raises(pilot.JournalError,match="checkpoint_divergence"):
        a.supervise("recover",expected_head=s["head"])
    assert a.anchor()==(2,s["head"],None,None)


def test_settled_reservation_rollback_refused(tmp_path):
    a,j,args,p,s,raw,sig=setup(tmp_path)
    s=to_phase(a,args,raw,sig,s,"approved")
    t=admit(a,"reserve",args,raw,sig,s,owner="worker-a")
    with sqlite3.connect(j.c.path) as db:
        db.execute("DELETE FROM events WHERE seq=3")
    assert j.read()==s
    with pytest.raises(pilot.JournalError,match="checkpoint_divergence"):
        a.recover()
    with pytest.raises(pilot.JournalError,match="checkpoint_divergence"):
        admit(a,"reserve",args,raw,sig,s,owner="worker-b")
    assert a.anchor()==(3,t["head"],None,None)


def test_competing_reservation_processes(tmp_path,record_testsuite_property):
    a,j,args,p,s,raw,sig=setup(tmp_path)
    s=to_phase(a,args,raw,sig,s,"approved")
    exits=join_all([spawn(a,args,raw,sig,s,None,owner=o) for o in ("worker-a","worker-b")])
    assert sorted(exits)==[0,74]
    t=a.recover()
    assert_settled(a,t)
    assert t["sequence"]==3 and pilot.balances(t)==(1,1,1)
    assert t["operations"]["op-a"]["owner"]==("worker-a","worker-b")[exits.index(0)]
    record_testsuite_property("oi10_r4c2c2_reserve_race",json.dumps(dict(
        exits=exits,sequence=t["sequence"],balances=pilot.balances(t))))
