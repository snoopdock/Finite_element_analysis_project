import java.nio.file.*;
import java.util.*;
import nl.utwente.groove.grammar.*;
import nl.utwente.groove.grammar.host.*;
import nl.utwente.groove.grammar.model.*;
import nl.utwente.groove.grammar.rule.*;
import nl.utwente.groove.grammar.type.*;
import nl.utwente.groove.graph.GraphRole;
import nl.utwente.groove.graph.plain.PlainGraph;
import nl.utwente.groove.io.Groove;
import nl.utwente.groove.io.graph.GxlIO;
import nl.utwente.groove.io.graph.NodeNrDispenser;
import nl.utwente.groove.lts.GTS;
import nl.utwente.groove.match.*;
import nl.utwente.groove.transform.RuleApplication;
import nl.utwente.groove.util.*;
import nl.utwente.groove.util.DeltaMap.Delta;

/** Independent G03.2b fixture probe; no change to the original grammar.
 * APIs cross-checked against GROOVE 8.0.0 source and its regression tests.
 */
public class ModernSemantics {
    static int checks=0, cases=0, applications=0;
    static void require(boolean ok,String label) {
        if(!ok) throw new IllegalStateException(label);
        checks++;
    }
    static void pass(String name,Object detail) {
        cases++;
        System.out.println("CASE\t"+name+"\t"+detail);
    }
    static GrammarProperties props(String version,String... kv) {
        var p=new GrammarProperties(true);
        p.setGrammarVersion(version);
        for(int i=0;i<kv.length;i+=2)p.setProperty(kv[i],kv[i+1]);
        return p;
    }
    static void repair(String name,String version,Semantics expected,boolean ids,String... kv) {
        var p=props(version,kv);
        var q=p.repairVersion();
        require(q.getGrammarVersion().equals(version),name+" version stamp");
        require(q.getSemantics()==expected,name+" semantics");
        require(q.isUseStoredNodeIds()==ids,name+" stored IDs");
        require(q.getProperty("parallelEdges")==null,name+" legacy key");
        pass(name,expected+" storedIDs="+ids);
    }
    static void properties() {
        repair("old-default","3.6",Semantics.SPO_SIMPLE,true);
        repair("current-default","3.12",Semantics.SPO_MULTI,false);
        repair("old-legacy-none","3.6",Semantics.SPO_SIMPLE,true,"parallelEdges","none");
        repair("old-legacy-spo","3.6",Semantics.SPO_MULTI,true,"parallelEdges","SPO");
        repair("old-legacy-dpo","3.6",Semantics.DPO,true,"parallelEdges","DPO");
        repair("current-legacy-dpo","3.12",Semantics.DPO,false,"parallelEdges","DPO");
        repair("old-stale-parallel","3.6",Semantics.SPO_SIMPLE,true,"parallelEdges","true");
        repair("old-explicit-dpo","3.6",Semantics.DPO,true,"semantics","DPO");
        // Source-derived risk: default-value canonicalization can discard the explicit intent.
        var explicit=props("3.6","semantics","SPO-multi");
        var explicitResult=explicit.repairVersion();
        System.out.println("DIAGNOSTIC\texplicit-old-default\tstored="+explicit.getProperty("semantics")+"\teffective="+explicitResult.getSemantics());
        require(explicit.getProperty("semantics")==null && explicitResult.getSemantics()==Semantics.SPO_SIMPLE,"source-derived explicit-default prediction");
        pass("explicit-old-default",explicitResult.getSemantics());
        var first=props("3.6","parallelEdges","SPO").repairVersion();
        var second=first.repairVersion();
        System.out.println("DIAGNOSTIC\trepeated-repair\tfirst="+first.getSemantics()+"\tsecond="+second.getSemantics());
        require(first.getSemantics()==Semantics.SPO_MULTI && second.getSemantics()==Semantics.SPO_SIMPLE,"source-derived repeated-repair prediction");
        pass("repeated-repair",first.getSemantics()+" -> "+second.getSemantics());
        for(String v:List.of("true","false","banana")) {
            var p=props("3.12","ignoreRegExp",v).repairVersion();
            require(p.getProperty("ignoreRegExp")==null,"legacy regex removed");
            require(p.getRegExpMatching()==(v.equals("true")?RegExpMatching.SLOPPY:RegExpMatching.FAITHFUL),"regex conversion "+v);
            pass("regex-repair-"+v,p.getRegExpMatching());
        }
        var p=props("3.6","disabledRules","alpha beta sub.rule 1bad");
        var delta=new DeltaMap<QualName>(); delta.set(QualName.parse("alpha"),Delta.ADD);
        p.setRuleEnabling(delta);
        var q=p.repairVersion();
        require(q.getProperty("disabledRules")==null,"legacy rules removed");
        require(q.getRuleEnabling().entrySet().size()==3,"delta size");
        require(q.getRuleEnabling().get(QualName.parse("alpha"))==Delta.ADD,"existing force-enable wins");
        require(q.getRuleEnabling().get(QualName.parse("beta"))==Delta.REMOVE,"legacy disable");
        require(q.getRuleEnabling().get(QualName.parse("sub.rule"))==Delta.REMOVE,"qualified disable");
        pass("rule-repair",q.getRuleEnabling());
        for(Semantics s:Semantics.values()) {
            var v=new GrammarProperties(true); v.setSemantics(s);
            v.setCheckDangling(false);
            require(v.isCheckDangling()==(s==Semantics.DPO),"effective dangling off "+s);
            v.setCheckDangling(true);
            require(v.isCheckDangling(),"effective dangling on "+s);
            pass("dangling-property-"+s,"false-input="+(s==Semantics.DPO)+" true-input=true");
        }
    }
    static void numbering() {
        boolean old=NodeNrDispenser.isIdBased();
        try {
            NodeNrDispenser.setIdBased(true);
            var a=NodeNrDispenser.newInstance();
            require(a.compute("n17")==17 && a.compute("p3")==3 && a.compute("other3")==3,"stored suffix and collision");
            NodeNrDispenser.setIdBased(false);
            var b=NodeNrDispenser.newInstance();
            require(b.compute("n17")==0 && b.compute("p3")==1 && b.compute("other3")==2,"sequential numbering");
            require(a.compute("n91")==91,"existing dispenser independent of toggle");
            pass("numbering","suffix collision; fresh sequential; existing unchanged");
        } finally {NodeNrDispenser.setIdBased(old);}
    }
    static void roundTrip(Path work,boolean simple) throws Exception {
        var g=new PlainGraph("test",GraphRole.HOST,simple);
        var a=g.addNode();var b=g.addNode();
        g.addEdge(a,"a",b);g.addEdge(a,"a",b);
        int expected=simple?1:2;
        require(g.edgeCount()==expected,"parallel cardinality");
        var file=work.resolve(simple?"simple.gxl":"multi.gxl").toFile();
        GxlIO.instance().saveGraph(g,file);
        require(Files.readString(file.toPath()).contains("edgeids=\""+(!simple)+"\""),"edgeids serialization");
        var h=GxlIO.instance().loadGraph(file).toPlainGraph();
        require(h.isSimple()==simple && h.nodeCount()==2 && h.edgeCount()==expected,"GXL roundtrip");
        require(h.edgeSet().stream().allMatch(e->e.label().text().equals("a")&&!e.source().equals(e.target())),"GXL edge labels and incidence");
        pass(simple?"gxl-simple":"gxl-multi",expected);
    }
    static void bundle(int k,int n,boolean injective,int expected) throws Exception {
        var t=new ImplicitTypeGraph();t.addLabel("a");t.setFixed();
        var rf=RuleFactory.newInstance(t.getFactory());
        var pattern=new RuleGraph("pattern",injective,false,rf);
        var r0=rf.createNode();var r1=rf.createNode();
        pattern.addNode(r0);pattern.addNode(r1);
        for(int i=0;i<k;i++)pattern.addEdge(rf.createEdge(r0,rf.createLabel("a"),r1,i));
        var cond=new Condition("bundle",Condition.Op.FORALL,pattern,null,new GrammarProperties(true));
        cond.setTypeGraph(t);cond.setFixed();
        var hf=HostFactory.newInstance(t.getFactory(),false);
        var h=new DefaultHostGraph("host",hf);
        var h0=h.addNode();var h1=h.addNode();
        for(int i=0;i<n;i++)h.addEdge(h0,"a",h1);
        h.setFixed();
        var matches=MatcherFactory.instance(false).createMatcher(cond).findAll(h,null);
        require(h.edgeCount()==n && pattern.edgeCount()==k,"bundle structure");
        require(matches.size()==expected,"bundle multiplicity "+k+"/"+n+"/"+injective);
        var maps=new HashSet<Set<String>>();
        for(var match:matches) {
            var m=match.getPatternMap();
            require(m.getNode(r0).equals(h0)&&m.getNode(r1).equals(h1),"bundle endpoint mapping");
            var images=new HashSet<HostEdge>();
            var rows=new HashSet<String>();
            for(var e:pattern.edgeSet()) {
                var image=m.getEdge(e);
                require(image!=null && h.edgeSet().contains(image),"bundle image");
                images.add(image);rows.add(e.toString()+"#"+e.getNumber()+" -> "+image.toString()+"#"+image.getNumber());
            }
            require(!injective || images.size()==k,"injective bundle images");
            require(maps.add(rows),"distinct edge-identity maps");
        }
        pass("bundle-"+k+"-"+n+"-"+injective,matches.size());
    }
    static long aEdges(HostGraph h) {
        return h.edgeSet().stream().filter(e->e.label().text().equals("a")).count();
    }
    static void fixture(Path base,String name,Semantics semantics,RegExpMatching regex,int expectedNodes,int beforeEdges,int expected) throws Exception {
        var m=Groove.loadGrammar(base.resolve(name+".gps").toString());
        var grammar=m.toGrammar();
        var properties=grammar.getProperties();
        require(properties.getSemantics()==semantics && properties.getRegExpMatching()==regex,name+" effective properties");
        require(properties.isCheckDangling()==semantics.isDPO(),name+" dangling property");
        var h=new GTS(grammar).startState().getGraph();
        require(h.isSimple()==!semantics.isMulti(),name+" representation");
        require(h.nodeCount()==expectedNodes && aEdges(h)==beforeEdges,name+" source structure");
        var nodes=new HashSet<>(h.nodeSet());var edges=new HashSet<>(h.edgeSet());
        var rule=grammar.getRule(QualName.parse("probe"));
        require(rule!=null,name+" rule");
        var matches=rule.getProver().getAllMatches(h);
        System.out.println("MATCH_COUNT\t"+name+"\t"+matches.size());
        require(matches.size()==expected,name+" admitted proof count");
        for(var proof:matches) {
            if(++applications>200)throw new IllegalStateException("application cap");
            var app=new RuleApplication(new nl.utwente.groove.transform.Record(grammar,h.getFactory()).getEvent(proof),h);
            var target=app.getTarget();
            require(new HashSet<>(target.nodeSet()).equals(nodes),name+" nodes retained");
            require(aEdges(target)==beforeEdges-1 && target.edgeCount()==h.edgeCount()-1,name+" exactly one edge deleted");
            require(edges.containsAll(target.edgeSet()),name+" no unexpected created edge");
            require(new HashSet<>(h.nodeSet()).equals(nodes)&&new HashSet<>(h.edgeSet()).equals(edges),name+" source unchanged");
            System.out.println("WITNESS\t"+name+"\t"+proof.getPatternMap()+"\t"+app.getMorphism()+"\t"+target.edgeSet());
        }
        pass(name,"matches="+matches.size()+" sourceEdges="+beforeEdges);
    }
    public static void main(String[] args) throws Exception {
        properties();numbering();
        Path base=Path.of(args[0]);
        roundTrip(base,true);roundTrip(base,false);
        bundle(2,2,false,4);bundle(2,2,true,2);bundle(2,1,false,1);bundle(2,1,true,0);bundle(2,3,true,6);bundle(2,3,false,9);
        fixture(base,"overlap-spo",Semantics.SPO_MULTI,RegExpMatching.FAITHFUL,2,1,1);
        fixture(base,"overlap-dpo",Semantics.DPO,RegExpMatching.FAITHFUL,2,1,0);
        fixture(base,"overlap-dpo-positive",Semantics.DPO,RegExpMatching.FAITHFUL,4,2,2);
        fixture(base,"regex-faithful",Semantics.DPO,RegExpMatching.FAITHFUL,2,1,0);
        fixture(base,"regex-sloppy",Semantics.DPO,RegExpMatching.SLOPPY,2,1,1);
        fixture(base,"regex-faithful-positive",Semantics.DPO,RegExpMatching.FAITHFUL,2,2,2);
        fixture(base,"regex-spo",Semantics.SPO_SIMPLE,RegExpMatching.FAITHFUL,2,1,1);
        System.out.println("G03.2b_PASS\tcases="+cases+"\tchecks="+checks+"\tapplications="+applications);
    }
}
