import java.nio.charset.StandardCharsets;
import java.util.*;
import nl.utwente.groove.algebra.AlgebraFamily;
import nl.utwente.groove.explore.*;
import nl.utwente.groove.explore.config.*;
import nl.utwente.groove.explore.feature.*;
import nl.utwente.groove.grammar.*;
import nl.utwente.groove.grammar.host.*;
import nl.utwente.groove.grammar.model.*;
import nl.utwente.groove.grammar.rule.*;
import nl.utwente.groove.io.Groove;
import nl.utwente.groove.lts.*;
import nl.utwente.groove.match.Proof;
import nl.utwente.groove.transform.RuleApplication;
import nl.utwente.groove.util.QualName;
import nl.utwente.groove.util.Version;

/** G03.3.3: native-only exploration and structured evidence export.
 * No reference TSV or mathematical state-space keys are read by this class.
 */
public class ModernBfs {
    static final int STATE_CAP=5000, EDGE_CAP=30000, PROOF_CAP=30000;
    static final Set<String> PROPS=Set.of("hasLeader","hasMsg","twoLeaders");
    static final Set<String> TRANS=Set.of("create-msg","del-proc","discard","discard2","first-proc","forward","leader");
    static final IdentityHashMap<Object,Integer> frames=new IdentityHashMap<>();
    static Grammar grammar;
    static int proofs=0, exportErrors=0;
    static void need(boolean ok,String message){if(!ok)throw new IllegalStateException(message);}
    static String enc(Object x){return Base64.getEncoder().encodeToString(String.valueOf(x).getBytes(StandardCharsets.UTF_8));}
    static void line(Object... f){StringJoiner s=new StringJoiner("\t");for(Object x:f)s.add(String.valueOf(x));System.out.println(s);}
    static int frame(Object f){return frames.computeIfAbsent(f,k->frames.size());}
    static Rule rule(String name){Rule r=grammar.getRule(QualName.name(name));need(r!=null,"missing "+name);return r;}
    static GrammarModel load(String gps)throws Exception{
        need(Version.getCurrentGrooveVersion().equals("8.0.0"),"binary version");
        need(System.getProperty("java.specification.version").equals("21"),"Java 21");
        GrammarModel m=Groove.loadGrammar(gps);
        line("GRAMMAR_ERRORS",enc(m.getErrors()));
        need(!m.hasErrors(),"grammar errors");
        grammar=m.toGrammar();
        GrammarProperties p=grammar.getProperties();
        need(p.getGrammarVersion().equals("3.6")&&p.getSemantics()==Semantics.SPO_SIMPLE
            &&p.isCheckDangling()&&!p.isInjective()&&p.isCheckIsomorphism()&&p.isUseStoredNodeIds()
            &&p.getAlgebraFamily()==AlgebraFamily.DEFAULT&&p.getMatchBound()==10000
            &&p.getRegExpMatching()==RegExpMatching.FAITHFUL,"effective grammar profile");
        need(m.getActiveNames(ResourceKind.HOST).equals(Set.of(QualName.name("start-4")))
            &&m.getActiveNames(ResourceKind.TYPE).equals(Set.of(QualName.name("type")))
            &&m.getActiveNames(ResourceKind.CONTROL).isEmpty(),"resources");
        need(p.getExplorationName()==null,"unexpected named exploration");
        need(ExploreType.parseLegacy(p).getIdentifier().equals("default"),"legacy exploration not default");
        need(ExploreType.ofGrammar(m).getIdentifier().equals("default"),"effective exploration not default");
        Set<String> all=new TreeSet<>(),active=new TreeSet<>(),expected=new TreeSet<>(TRANS);expected.addAll(PROPS);
        for(QualName n:m.getNames(ResourceKind.RULE))all.add(n.toString());
        for(Rule r:grammar.getAllRules()){
            String n=r.getQualName().toString();need(active.add(n),"duplicate rule");
            need(r.isProperty()==PROPS.contains(n)&&!r.getCondition().isInjective(),"role/injectivity "+n);
            line("RULE",n,r.getRole(),r.getPriority(),r.getCondition().isInjective());
        }
        need(active.equals(expected),"active rules");expected.add("add-proc");need(all.equals(expected),"rule resources");
        line("PROFILE",Version.getCurrentGrooveVersion(),System.getProperty("java.version"),p.getGrammarVersion(),
            p.getSemantics(),p.isCheckDangling(),p.isInjective(),p.isUseStoredNodeIds(),p.getAlgebraFamily(),
            p.getMatchBound(),p.getRegExpMatching(),p.isCheckIsomorphism(),enc(p));
        return m;
    }
    static void raw(String scope,String id,HostGraph h){
        need(h.isSimple(),"non-simple host");
        line("GRAPH",scope,id,h.nodeCount(),h.edgeCount(),h.checkTypeConstraints().isEmpty(),enc(h.checkTypeConstraints()));
        for(HostNode n:h.nodeSet()){
            if(n instanceof ValueNode v){
                boolean family=v.getAlgebra()==grammar.getProperties().getAlgebraFamily().getAlgebra(v.getSort());
                line("N",scope,id,n.getNumber(),"VALUE",enc(v.getSort()),enc(v.toJavaValue()),family,enc(v.getSymbol()));
            }else line("N",scope,id,n.getNumber(),"OBJECT",enc(n.getType().label().text()),"-",true,"-");
        }
        for(HostEdge e:h.edgeSet())line("E",scope,id,e.getNumber(),e.source().getNumber(),e.label().getRole().name(),enc(e.label().text()),e.target().getNumber());
    }
    static void pattern(String scope,String id,String kind,RuleToHostMap m,HostGraph h){
        line("MAP",scope,id,kind,m!=null,m==null?0:m.nodeMap().size(),m==null?0:m.edgeMap().size());
        if(m==null)return;
        for(var e:m.nodeMap().entrySet()){
            var key=e.getKey();var image=e.getValue();
            line("MN",scope,id,kind,key.getNumber(),image.getNumber(),enc(key.getType().label().text()));
            if(!h.nodeSet().contains(image)){
                // Match algebra can produce values outside the stored graph.
                // This profile admits only the Boolean true test constant.
                need(image instanceof ValueNode && key instanceof VariableNode,
                    "out-of-graph non-algebraic match image");
                ValueNode value=(ValueNode)image;VariableNode variable=(VariableNode)key;
                var family=grammar.getProperties().getAlgebraFamily();
                need(variable.hasConstant()&&variable.getSort()==value.getSort()
                    &&value.getSort().toString().equals("bool")
                    &&value.getAlgebra()==family.getAlgebra(value.getSort())
                    &&Boolean.TRUE.equals(value.toJavaValue()),"unsupported off-graph value");
                Object constant=family.toValue(variable.getConstant());
                need(Boolean.TRUE.equals(constant)&&constant.equals(value.getValue()),"guard constant mismatch");
                line("MV",scope,id,kind,key.getNumber(),image.getNumber(),
                    enc(value.getSort()),enc(value.toJavaValue()),true,enc(constant),enc(value.getSymbol()));
            }
        }
        for(var e:m.edgeMap().entrySet()){
            RuleEdge a=e.getKey();HostEdge b=e.getValue();
            line("ME",scope,id,kind,a.getNumber(),a.source().getNumber(),enc(a.label().text()),a.target().getNumber(),
                b.getNumber(),b.source().getNumber(),enc(b.label().text()),b.target().getNumber());
        }
    }
    static void morphism(String scope,String id,HostGraphMorphism m){
        line("MORPH",scope,id,m.nodeMap().size(),m.edgeMap().size());
        for(var e:m.nodeMap().entrySet())line("HN",scope,id,e.getKey().getNumber(),e.getValue().getNumber());
        for(var e:m.edgeMap().entrySet()){
            HostEdge a=e.getKey(),b=e.getValue();
            line("HE",scope,id,a.getNumber(),a.source().getNumber(),enc(a.label().text()),a.target().getNumber(),
                b.getNumber(),b.source().getNumber(),enc(b.label().text()),b.target().getNumber());
        }
    }
    static void application(String scope,String id,RuleApplication app){
        var nativeMorphism=app.getMorphism();
        morphism(scope,id,nativeMorphism);
        // GROOVE 8.0.0 collectComatch reads the constructor-supplied
        // addedNodes array, not the lazily generated effect. For this
        // original grammar only create-msg can create a node on this
        // carrier. Reconstruct the SAME application with its actual target
        // and uniquely identified created object; do not generate a target
        // from the mathematical reference or invent a general coanchor order.
        var creators=app.getRule().getCreatorNodes();
        RuleApplication witness=app;
        if(creators.length>0){
            need(app.getRule().getQualName().toString().equals("create-msg")&&creators.length==1,
                "unsupported creator coanchor cardinality");
            HostGraph src=app.getSource(),dst=app.getTarget();
            List<? extends HostNode> added=dst.nodeSet().stream()
                .filter(n->!(n instanceof ValueNode)&&!src.nodeSet().contains(n)).toList();
            need(added.size()==1&&added.get(0).getType().equals(creators[0].getType())
                &&added.get(0).getType().label().text().equals("Msg"),"unique native created Msg");
            HostNode created=added.get(0);
            witness=new RuleApplication(app.getEvent(),src,dst,new HostNode[]{created});
            need(witness.getTarget()==dst&&witness.getSource()==src,"reconstructed application graph identity");
            var reconstructed=witness.getMorphism();
            need(reconstructed.nodeMap().equals(nativeMorphism.nodeMap())
                &&reconstructed.edgeMap().equals(nativeMorphism.edgeMap()),"reconstructed morphism mismatch");
            var creatorImages=witness.getComatch().get(creators[0]);
            need(creatorImages!=null&&creatorImages.size()==1&&creatorImages.contains(created),
                "creator comatch image mismatch");
            line("COMATCH_RECONSTRUCTION",scope,id,creators[0].getNumber(),created.getNumber());
        }
        var co=witness.getComatch();
        line("COMATCH",scope,id,co.size());
        for(var e:co.entrySet()){
            var images=e.getValue();line("CN",scope,id,e.getKey().getNumber(),images==null?"-":images.stream().map(n->Integer.toString(n.getNumber())).sorted().toList());
        }
    }
    static HostGraph select(String label,HostGraph h,String name,Set<String> expected)throws Exception{
        List<HostGraph> hits=new ArrayList<>();
        var before=ModernAdmission.snapshot(h);
        raw("replay-source",label,h);
        var r=rule(name);var candidates=r.getProver().getMatcher(h.isSimple()).findAll(h,null);
        int admittedRaw=0,index=0;
        for(var t:candidates){
            boolean ok=r.getProver().isValidPatternMap(h,t.getPatternMap());
            if(ok)admittedRaw++;
            line("RAW_MATCH",label,index,ok);
            pattern("replay-raw",label+"-"+index++,"pattern",t.getPatternMap(),h);
        }
        var matches=r.getProver().getAllMatches(h);
        line("REPLAY_COUNT",label,name,candidates.size(),admittedRaw,matches.size());
        for(Proof p:matches){
            need(++proofs<=200,"replay application cap");String id=label+"-"+proofs;
            var app=new RuleApplication(new nl.utwente.groove.transform.Record(grammar,h.getFactory()).getEvent(p),h);
            var target=app.getTarget();
            raw("replay-target",id,target);pattern("replay-proof",id,"pattern",p.getPatternMap(),h);
            application("replay-proof",id,app);
            boolean hit=ModernAdmission.project(target).equals(expected);
            line("REPLAY_APPLICATION",label,id,name,hit,enc(ModernAdmission.project(target)));
            if(hit)hits.add(target);
            need(ModernAdmission.snapshot(h).equals(before),"replay mutated source");
        }
        need(hits.size()==1,"replay target multiplicity "+label+" actual="+hits.size());
        line("REPLAY_PASS",label);return hits.get(0);
    }
    static void replay(GrammarModel model)throws Exception{
        ModernAdmission.grammar=grammar;ModernAdmission.executableOnly=true;
        HostGraph start=new GTS(grammar).startState().getGraph();
        Set<String> s=ModernAdmission.rows("C","C:count=4","P1","P2","P3","P4","P1:follower","P2:follower","P3:follower","P4:follower","P1>next>P2","P2>next>P3","P3>next>P4","P4>next>P1");
        need(ModernAdmission.project(start).equals(s),"initial");
        HostGraph h=start;Set<String> e=s;
        for(int[] d:new int[][]{{1,2,3},{1,3,4},{1,4,1}}){
            e=ModernAdmission.deleted(e,d[0],d[1],d[2]);h=select("empty-delete-"+d[1],h,"del-proc",e);
        }
        h=select("singleton-deletion",h,"del-proc",ModernAdmission.rows("C","C:count=4"));
        for(String n:TRANS)need(rule(n).getProver().getAllMatches(h).isEmpty(),"empty transformer "+n);
        for(String n:PROPS)need(rule(n).getProver().getAllMatches(h).isEmpty(),"empty property "+n);
        line("DISCRIMINATOR","singleton-deletion","PASS");
        e=ModernAdmission.change(s,new String[]{},"M1","P1>has>M1");h=select("alias-create1",start,"create-msg",e);
        e=ModernAdmission.change(e,new String[]{"P1>has>M1"},"P2>has>M1");h=select("alias-forward1",h,"forward",e);
        for(int[] d:new int[][]{{4,1,2},{3,4,2},{2,3,2}}){
            e=ModernAdmission.deleted(e,d[0],d[1],d[2]);h=select("alias-delete-"+d[1],h,"del-proc",e);
        }
        h=select("self-forward",h,"forward",e);
        line("DISCRIMINATOR","self-forward","PASS");
        e=ModernAdmission.change(e,new String[]{},"M2","P2>has>M2");h=select("alias-create2",h,"create-msg",e);
        e=ModernAdmission.change(e,new String[]{"M2","P2>has>M2","P2>next>P2","P2:follower"},"P2:leader");
        h=select("self-election",h,"leader",e);
        line("DISCRIMINATOR","self-election","PASS");
        e=ModernAdmission.change(e,new String[]{},"M2","P2>has>M2");h=select("alias-leader-create2",h,"create-msg",e);
        for(String n:TRANS)need(rule(n).getProver().getAllMatches(h).isEmpty(),"elected singleton transformer "+n);
        line("REPLAY_COMPLETE",proofs);
    }
    static class Census implements GTSListener {
        int states,edges;
        public void addUpdate(GTS g,GraphState s){need(++states<=STATE_CAP,"native state cap");line("DISCOVER",states,s.getNumber());}
        public void addUpdate(GTS g,GraphTransition t){
            need(++edges<=EDGE_CAP,"native edge cap");
            line("EVENT",edges,t.source().getNumber(),t.target().getNumber(),t.getAction().getQualName(),t.getRole().name());
        }
    }
    static int open(GTS g){return (int)g.nodeSet().stream().filter(s->!s.isClosed()).count();}
    static void bfs(GrammarModel model,boolean bounded)throws Exception{
        var config=new ExploreConfig();
        if(bounded)config.put(ExploreKey.BOUND,Bound.INITIAL.createSetting());
        var type=ExploreTypeConverter.toExploreType(config);
        var realisation=type.realise(grammar);
        for(ExploreKey k:ExploreKey.values())line("EXPLORE_SETTING",k.getName(),enc(config.get(k)));
        line("EXPLORE_REQUEST",bounded?"bounded-initial":"complete",type.getIdentifier(),type.getResultCount(),realisation.strategy().getClass().getName(),realisation.collector().getClass().getName());
        need(type.getResultCount()==0,"result limit");
        GTS g=type.newGTS(model);grammar=g.getGrammar();
        Census c=new Census();g.addLTSListener(c);
        var exploration=type.newExploration(g);
        var start=g.startState();
        need(g.getCollapseMode()==GTS.CollapseMode.COLLAPSE_ISO_STRONG&&g.isPersistent()&&g.isStoring(),"collapse/storage");
        line("GTS_PROFILE",g.getCollapseMode(),g.isPersistent(),g.isStoring(),g.getAlgebraFamily(),STATE_CAP,EDGE_CAP,PROOF_CAP,start.getNumber());
        exploration.play();
        int opened=open(g);
        line("STOP",exploration.isInterrupted(),exploration.isHalted(),g.getOpenStateCount(),opened,g.getErrorStateCount(),g.nodeSet().size(),g.edgeSet().size(),c.states,c.edges,enc(exploration.getLastMessage()),exploration.getResult().getStates().size());
        need(!exploration.isInterrupted()&&!exploration.isHalted()&&g.getErrorStateCount()==0,"native halted/error");
        need(c.states==g.nodeSet().size()&&c.edges==g.edgeSet().size(),"listener/retained census");
        if(bounded){need(opened>0&&g.getOpenStateCount()>0,"bounded control did not leave open states");line("BOUNDED_REJECTED",opened);return;}
        need(opened==0&&g.getOpenStateCount()==0&&g.isStoring(),"incomplete native frontier");
        line("BFS_BEGIN",start.getNumber(),g.nodeSet().size(),g.edgeSet().size());
        List<GraphState> states=new ArrayList<>(g.nodeSet());states.sort(Comparator.comparingInt(GraphState::getNumber));
        int transitions=0;
        for(GraphState s:states){
            String id=Integer.toString(s.getNumber());HostGraph h=s.getGraph();
            line("S",id,s.isClosed(),s.isFull(),s.isPublic(),s.isError(),s.isAbsent(),s.isInner(),s.isTransient(),s.isFinal(),
                frame(s.getPrimeFrame()),frame(s.getActualFrame()),enc(s.getPrimeFrame()),enc(s.getActualFrame()),
                enc(Arrays.deepToString(s.getPrimeStack())),enc(Arrays.deepToString(s.getActualStack())),s.getStatus(),s.getActualFrame().isTrial());
            need(s.isClosed()&&s.isFull()&&s.isPublic()&&!s.isError()&&!s.isAbsent()&&!s.isInner()&&!s.isTransient()&&!s.getActualFrame().isTrial(),"state status "+id);
            raw("state",id,h);
            var before=ModernAdmission.snapshot(h);
            for(String name:new TreeSet<>(PROPS)){
                var p=rule(name).getProver().getAllMatches(h);
                line("Q",id,name,p.size());
                int i=0;for(Proof q:p)pattern("property",id+"-"+name+"-"+i++,"pattern",q.getPatternMap(),h);
            }
            for(String name:new TreeSet<>(TRANS)){
                var r=rule(name);var matches=r.getProver().getAllMatches(h);
                line("C",id,name,matches.size());
                if(name.equals("del-proc")||name.equals("discard2")){
                    var candidates=r.getProver().getMatcher(h.isSimple()).findAll(h,null);
                    line("D",id,name,candidates.size(),matches.size());
                }
                for(Proof p:matches){
                    need(++proofs<=PROOF_CAP,"native direct proof cap");String pid=Integer.toString(proofs);
                    line("P",pid,id,name);pattern("proof",pid,"pattern",p.getPatternMap(),h);
                    var app=new RuleApplication(new nl.utwente.groove.transform.Record(grammar,h.getFactory()).getEvent(p),h);
                    raw("proof-target",pid,app.getTarget());application("proof",pid,app);
                    need(ModernAdmission.snapshot(h).equals(before),"direct application mutated retained source");
                }
            }
            for(GraphTransition t:s.getTransitions(GraphTransition.Claz.ANY)){
                need(t instanceof RuleTransition,"unexpected recipe");var r=(RuleTransition)t;String tid=Integer.toString(++transitions);
                line("T",tid,id,r.target().getNumber(),r.getAction().getQualName(),r.getAction().isProperty(),r.getRole().name(),
                    r.isPublicStep(),r.isInnerStep(),r.isPartialStep(),r.isSymmetry(),enc(r.getStep()),enc(r.text(true)));
                try{
                    pattern("transition",tid,"anchor",r.getEvent().getAnchorMap(),h);
                    var proof=r.getProof();
                    pattern("transition",tid,"proof",proof==null?null:proof.getPatternMap(),h);
                    morphism("transition",tid,r.getMorphism());
                }catch(RuntimeException ex){exportErrors++;line("EXPORT_ERROR",tid,enc(ex));}
            }
        }
        line("BFS_END",g.nodeSet().size(),g.edgeSet().size(),transitions,proofs,exportErrors,open(g));
        need(transitions==g.edgeSet().size()&&c.states==g.nodeSet().size()&&c.edges==g.edgeSet().size()&&open(g)==0,"export inventory changed");
        need(exportErrors==0,"witness export errors");
        line("G03.3.3_NATIVE_CLOSED",g.nodeSet().size(),g.edgeSet().size(),proofs);
    }
    public static void main(String[] args)throws Exception{
        need(args.length==2&&Set.of("replay","bounded","complete").contains(args[1]),"mode");
        var m=load(args[0]);
        if(args[1].equals("replay"))replay(m);else bfs(m,args[1].equals("bounded"));
    }
}
