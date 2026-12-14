import java.util.*;
import nl.utwente.groove.explore.*;
import nl.utwente.groove.explore.config.*;
import nl.utwente.groove.explore.feature.*;
import nl.utwente.groove.grammar.model.GrammarModel;
import nl.utwente.groove.graph.*;
import nl.utwente.groove.graph.plain.PlainLabel;
import nl.utwente.groove.lts.*;
import nl.utwente.groove.verify.*;

/** G03.4c. No reference states, expected verdicts or counts read by native code. */
public class ModernCtl extends ModernBfs {
    static final String[][] CELLS={
        {"CTL-01","AG !twoLeaders"},
        {"CTL-02","AG EF hasLeader"},
        {"CTL-03","AF hasLeader"},
        {"CTL-04","EG !hasLeader"},
        {"CTL-05","AG (!hasLeader | AG hasLeader)"},
        {"CTL-06","AG (!hasLeader | hasMsg | AX hasMsg)"},
        {"DX-01","AX true"},
        {"DX-02","AX false"},
        {"DX-03","EX true"},
        {"DX-04","EX false"},
        {"DX-05","AF false"},
        {"DX-06","EG true"}
    };
    static final String[][] BOOLEAN={
        {"B01-raw","false -> false"},
        {"B01-safe","!false | false"},
        {"B02-raw","false -> true"},
        {"B02-safe","!false | true"},
        {"B03-raw","true -> false"},
        {"B03-safe","!true | false"},
        {"B04-raw","true -> true"},
        {"B04-safe","!true | true"},
        {"B05-raw","false <- false"},
        {"B05-safe","!false | false"},
        {"B06-raw","false <- true"},
        {"B06-safe","!true | false"},
        {"B07-raw","true <- false"},
        {"B07-safe","!false | true"},
        {"B08-raw","true <- true"},
        {"B08-safe","!true | true"},
        {"B09-raw","false <-> false"},
        {"B09-safe","(false & false) | (!false & !false)"},
        {"B10-raw","false <-> true"},
        {"B10-safe","(false & true) | (!false & !true)"},
        {"B11-raw","true <-> false"},
        {"B11-safe","(true & false) | (!true & !false)"},
        {"B12-raw","true <-> true"},
        {"B12-safe","(true & true) | (!true & !true)"}
    };
    // Completion is a distinct facade edge, never inserted into the native GTS.
    record Completion(Node source) implements Edge {
        public Node target(){return source;}
        public Label label(){return PlainLabel.parseLabel("deadlock-completion");}
        public EdgeRole getRole(){return EdgeRole.BINARY;}
        public boolean hasRole(EdgeRole role){return role==getRole();}
    }
    static final class Totalized implements CTLModelFacade {
        final CTLModelFacade base;
        final Map<Node,Completion> completion=new HashMap<>();
        Totalized(CTLModelFacade base){
            this.base=base;
            for(Node n:base.nodeSet()){
                boolean progress=false;
                for(Edge e:base.outEdges(n))if(e.getRole()==EdgeRole.BINARY)progress=true;
                if(!progress)completion.put(n,new Completion(n));
            }
        }
        public Node getRoot(){return base.getRoot();}
        public Set<? extends Node> nodeSet(){return base.nodeSet();}
        public int toIndex(Node n){return base.toIndex(n);}
        public Node toNode(int i){return base.toNode(i);}
        public List<Proposition> toProps(Node n){return base.toProps(n);}
        public Proposition toProp(Edge e){return e instanceof Completion?Proposition.literal(e.label().text()):base.toProp(e);}
        public Iterable<? extends Edge> outEdges(Node n){
            List<Edge> edges=new ArrayList<>();
            for(Edge e:base.outEdges(n))edges.add(e);
            if(completion.containsKey(n))edges.add(completion.get(n));
            return edges;
        }
    }
    static String ast(Formula f){
        if(f.isProp())return "P["+f.getProp()+"]";
        int a=f.getOp().getArity();
        String op=f.getOp().name();
        return a==0?op:a==1?op+"("+ast(f.getArg1())+")":op+"("+ast(f.getArg1())+","+ast(f.getArg2())+")";
    }
    static void evaluate(String route,String id,String text,CTLModelFacade model,GTS g){
        try{
            Formula parsed=Formula.parse(text);
            Formula f=Formula.parse(Logic.CTL,text).toCtlFormula();
            f.check(g);
            var marker=new CTLMarker(f,model);
            List<Integer> ids=marker.stateStream().map(Node::getNumber).sorted().toList();
            need(ids.size()==marker.getCount()&&new HashSet<>(ids).size()==ids.size(),"marker set cardinality");
            need(marker.hasValue()==ids.contains(model.getRoot().getNumber()),"marker initial membership");
            line("CTL",route,id,enc(text),enc(ast(parsed)),enc(ast(f)),ids.size(),marker.hasValue());
            for(int s:ids)line("SAT",route,id,s);
        }catch(Exception e){
            line("CTL_ERROR",route,id,enc(text),enc(e));
            e.printStackTrace(System.out);
        }
    }
    static void expose(String name,CTLModelFacade model,Map<GraphTransition,Integer> ids){
        line("FACADE",name,model.getClass().getName(),model.getRoot().getNumber(),model.nodeCount());
        Set<Integer> ix=new HashSet<>();
        for(Node n:model.nodeSet()){
            int i=model.toIndex(n);
            need(i>=0&&i<model.nodeCount()&&ix.add(i)&&model.toNode(i)==n,"facade index");
            line("F_NODE",name,n.getNumber(),i);
            for(Proposition p:model.toProps(n))line("F_PROP",name,n.getNumber(),enc(p));
            for(Edge e:model.outEdges(n)){
                String id;
                if(e instanceof Completion)id="C-"+n.getNumber();
                else{
                    need(e instanceof GraphTransition&&ids.containsKey(e),"facade edge not retained");
                    id=Integer.toString(ids.get((GraphTransition)e));
                }
                line("F_EDGE",name,id,e.source().getNumber(),e.target().getNumber(),e.getRole().name(),enc(model.toProp(e)));
            }
        }
        need(ix.size()==model.nodeCount(),"facade index census");
    }
    public static void main(String[] args)throws Exception{
        need(args.length==2&&Set.of("complete","bounded").contains(args[1]),"mode");
        GrammarModel model=load(args[0]);
        boolean bounded=args[1].equals("bounded");
        var config=new ExploreConfig();
        if(bounded)config.put(ExploreKey.BOUND,Bound.INITIAL.createSetting());
        var type=ExploreTypeConverter.toExploreType(config);
        var realisation=type.realise(grammar);
        for(ExploreKey k:ExploreKey.values())line("EXPLORE_SETTING",k.getName(),enc(config.get(k)));
        line("EXPLORE_REQUEST",args[1],type.getIdentifier(),type.getResultCount(),realisation.strategy().getClass().getName(),realisation.collector().getClass().getName());
        need(type.getResultCount()==0,"result limit");
        GTS g=type.newGTS(model);grammar=g.getGrammar();
        Census c=new Census();g.addLTSListener(c);
        var exp=type.newExploration(g);
        GraphState start=g.startState();
        need(g.getCollapseMode()==GTS.CollapseMode.COLLAPSE_ISO_STRONG&&g.isPersistent()&&g.isStoring(),"collapse/storage");
        line("GTS_PROFILE",g.getCollapseMode(),g.isPersistent(),g.isStoring(),g.getAlgebraFamily(),STATE_CAP,EDGE_CAP,PROOF_CAP,start.getNumber());
        exp.play();
        int opened=open(g);
        line("STOP",exp.isInterrupted(),exp.isHalted(),g.getOpenStateCount(),opened,g.getErrorStateCount(),g.nodeSet().size(),g.edgeSet().size(),c.states,c.edges,enc(exp.getLastMessage()),exp.getResult().getStates().size());
        need(!exp.isInterrupted()&&!exp.isHalted()&&g.getErrorStateCount()==0,"native halted/error");
        need(c.states==g.nodeSet().size()&&c.edges==g.edgeSet().size(),"listener/retained census");
        if(bounded){
            need(opened>0&&g.getOpenStateCount()>0,"bounded control did not leave open states");
            line("CTL_REFUSED_OPEN",opened);return;
        }
        need(opened==0&&g.getOpenStateCount()==0,"incomplete native frontier");
        line("CTL_BEGIN",start.getNumber(),g.nodeSet().size(),g.edgeSet().size());
        List<GraphState> states=new ArrayList<>(g.nodeSet());states.sort(Comparator.comparingInt(GraphState::getNumber));
        Map<GraphTransition,Integer> ids=new HashMap<>();
        Map<GraphState,List<String>> snapshots=new HashMap<>();
        Map<GraphState,Integer> status=new HashMap<>();
        for(GraphState s:states){
            String id=Integer.toString(s.getNumber());
            need(s.isClosed()&&s.isFull()&&s.isPublic()&&!s.isError()&&!s.isAbsent()&&!s.isInner()&&!s.isTransient()&&!s.getActualFrame().isTrial(),"state status "+id);
            line("S",id,s.isClosed(),s.isFull(),s.isPublic(),s.isError(),s.isAbsent(),s.isInner(),s.isTransient(),s.isFinal(),
                frame(s.getPrimeFrame()),frame(s.getActualFrame()),enc(s.getPrimeFrame()),enc(s.getActualFrame()),
                enc(Arrays.deepToString(s.getPrimeStack())),enc(Arrays.deepToString(s.getActualStack())),s.getStatus(),s.getActualFrame().isTrial());
            var h=s.getGraph();raw("state",id,h);snapshots.put(s,ModernAdmission.snapshot(h));status.put(s,s.getStatus());
            for(GraphTransition t:s.getTransitions(GraphTransition.Claz.ANY)){
                need(t instanceof RuleTransition,"non-rule transition");RuleTransition rt=(RuleTransition)t;
                need(rt.isPublicStep()&&!rt.isInnerStep()&&!rt.isPartialStep(),"non-public step");
                need(!ids.containsKey(t),"duplicate retained transition");
                int tid=ids.size()+1;ids.put(t,tid);
                line("T",tid,id,rt.target().getNumber(),rt.getAction().getQualName(),rt.getAction().isProperty(),rt.getRole().name());
                var proof=rt.getProof();need(proof!=null&&proof.getPatternMap()!=null,"missing native transition proof");
                pattern("transition",Integer.toString(tid),"proof",proof.getPatternMap(),h);
            }
        }
        need(ids.keySet().equals(g.edgeSet()),"retained edge coverage");
        CTLModelFacade actual=CTLModelFacade.newModel(exp.getResult());
        need(actual.getGTS()==g&&actual.getRoot()==start&&actual.nodeSet().equals(g.nodeSet()),"actual facade carrier");
        Totalized total=new Totalized(actual);
        expose("A_RAW",actual,ids);expose("T",total,ids);
        for(var route:List.of("A_RAW","T")){
            CTLModelFacade f=route.equals("A_RAW")?actual:total;
            for(String p:new TreeSet<>(PROPS))evaluate(route,"ATOM-"+p,p,f,g);
            for(String[] pair:CELLS)evaluate(route,pair[0],pair[1],f,g);
        }
        for(String[] pair:BOOLEAN)evaluate("A_RAW",pair[0],pair[1],actual,g);
        need(g.nodeSet().size()==states.size()&&g.nodeSet().containsAll(states)&&g.edgeSet().equals(ids.keySet())&&open(g)==0,"GTS mutated by CTL");
        for(GraphState s:states)need(snapshots.get(s).equals(ModernAdmission.snapshot(s.getGraph()))&&status.get(s)==s.getStatus(),"state mutated by CTL");
        line("CTL_END",states.size(),ids.size(),total.completion.size(),open(g),c.states,c.edges);
    }
}
