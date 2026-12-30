"""Measure the 95 residual IDs separately. Preserve the initial adverse outcomes."""
from contextlib import ExitStack, nullcontext
from unittest.mock import patch
from pathlib import Path
import json
import os
import sys
import pytest
import observe as o


def probe(item, record):
    import test_f2k6_production_traversal as prior
    import test_f2k6c4_historical_disposition as latest
    import test_f2k6c1_current_conformance as delivery
    import test_f2k6c2_mutation_conformance as mutation
    import test_f2k6c3_consumer_conformance as consumer
    import test_f2k6b2_correction_candidates as comp
    import test_f2b6_cumulative_extraction_gate as gate
    c,k=prior.candidate,prior.kernel
    p=item.callspec.params
    label=p['label'].removeprefix('control_')
    args=p['args']
    if label.startswith(('selector_', 'admission_', 'exclusion_C', 'p8_effect_', 'p8_final_')):
        prior.verify_historical_sources()
        states=[]
        original=k.State.begin
        def begin(state,*a,**kw):
            states.append(state)
            return original(state,*a,**kw)
        def snapshot():
            state,source=c.locate_state()
            if state is not None or not states:
                return c.actual_fault_state()
            if label.startswith('exclusion_C'):
                return c.ORIGINAL_FAULT_STATE()
            state=states[-1]
            return dict(examined=state.examined,steps=len(state.steps),hits=len(state.hits),
                        stop=state.stop_reason,visited=sorted(state.visited),source='last observed begin')
        with ExitStack() as stack:
            stack.enter_context(patch.object(c.selectors,'old_source',prior.inverse_selector))
            stack.enter_context(patch.object(c.mut,'baseline_source',lambda:prior.PINNED_SOURCES[c.REFERENCE]))
            stack.enter_context(patch.object(c,'neutral',k))
            stack.enter_context(patch.object(c.mut,'fault_state',snapshot))
            stack.enter_context(patch.object(k.State,'begin',begin))
            return direct(item,record)
    if label.startswith('mutation_'):
        return mutation.test_reached_current_production_mutation(args[0],record)
    if label.startswith('replay_'):
        return consumer.test_trusted_replay_successor(args[0],record)
    if label.startswith('untagged_'):
        return latest.test_current_untagged_provider(args[0],record)
    if label.startswith('native_legacy_'):
        return latest.test_current_native_subclass(args[0],record)
    if label.startswith('igraph_'):
        return delivery.test_actual_trusted_delivery_and_effect('igraph',*args,record)
    if label=='alias_swap':
        return latest.test_current_alias_swap_discriminator(record)
    if label in ('sort_fault','sort_visibility','trusted_bypass','trusted_growth','association_storage'):
        # No prototype installation. Use the same tests with the actual current builder.
        with patch.object(comp,'installed',lambda _:nullcontext()),patch.object(comp,'PairBuilder',k.PairBuilder):
            return p['procedure']('P',record)
    if label in ('legacy_alias_reverse','exact_list'):
        rows=gate.c09_r4_legacy(comp.char,c.obs,k)
        key='test_exact_list_type_assumption' if label=='exact_list' else 'test_alias_reversal_is_not_observable_from_values'
        record(key,json.dumps(rows[key]))
        return
    if label=='forced_fallback':
        case=c.spec.motif('M3')
        engine=c.obs.ad.NativeAdapterGraphTraversalEngine(c.spec.build_graph(case),'scipy',verify_parity=False)
        engine._uses_native_local_adjacency=False
        rows=comp.rows_for(engine,case.root)
        pairs=tuple((k.token_at(rows,i),n) for i,(_,n) in enumerate(rows))
        assert pairs==tuple(c.spec.incidences(case,case.root))
        result=c.obs.call(engine,case)
        c.spec.check_math(case,result)
        record(label,json.dumps([pairs,result.examined_edges]))
        return
    if label.startswith('alias_') or label in ('trusted_alias','legacy_plain'):
        case,graph=c.obs.alias_graph()
        backend=args[0] if args else 'reference'
        engine=(c.obs.service_module.SemanticGraphAnalysisService(graph).engine.traversal_engine
                if backend=='reference_owned' else c.obs.make_engine(backend,graph))
        baseline=c.obs.call(engine,case)
        old=engine._candidate_edges
        real=k.State.begin
        tokens=[]
        def begin(state,token,neighbor):
            pending=real(state,token,neighbor)
            if pending is not None:
                tokens.append(pending.token)
            return pending
        plain=label=='legacy_plain'
        context=patch.object(engine,'_candidate_edges',lambda *a,**kw:list(old(*a,**kw))) if plain else nullcontext()
        with context,patch.object(k.State,'begin',begin):
            actual=c.obs.call(engine,case)
        assert actual==baseline and actual.examined_edges==2 and len(actual.evidence)==1
        assert (engine.graph.edges[0] is engine.graph.edges[1])==backend.startswith('reference')
        assert tokens==([None,None] if plain else [0,1])
        assert plain or all(type(t) is int for t in tokens)
        record(label,json.dumps(dict(tokens=tokens,examined=actual.examined_edges,backend=backend)))
        return
    raise AssertionError(label)


if __name__=='__main__':
    direct=o.current
    o.current=probe
    o.Observer.pytest_pyfunc_call=pytest.hookimpl(tryfirst=True)(o.Observer.pytest_pyfunc_call)
    ids=set(json.loads(Path(__file__).with_name('residual.json').read_bytes()))
    assert len(ids)==95 and all(o.ledger(85)['catalog']['audit'][i][1]=='composite' for i in ids)
    assert o.git('rev-parse','HEAD')==os.environ['CANDIDATE']
    assert not o.git('status','--porcelain','--untracked-files=no')
    plugin=o.Observer('inner',ids)
    paths=sorted({i.split('::')[0] for i in ids})
    code=pytest.main(['-q','--tb=no','-p','no:cacheprovider','-o','enable_assertion_pass_hook=true',*paths],plugins=[plugin])
    assert not o.git('status','--porcelain','--untracked-files=no')
    Path(sys.argv[1]).write_text(json.dumps(dict(commit=o.git('rev-parse','HEAD'),tree=o.git('rev-parse','HEAD^{tree}'),
        python=sys.version,rows=plugin.rows,sources=plugin.sources,exit=int(code)),sort_keys=True))
    assert code in (0,1) and set(plugin.rows)==ids
    for row in plugin.rows.values():
        assert row['outcomes']['setup']==row['outcomes']['teardown']=='passed'
        assert row['outcomes']['call'] in ('passed','failed') and not row.get('missing')
