import java.util.*;
import java.util.stream.Collectors;
import java.lang.reflect.InvocationTargetException;
import nl.utwente.groove.explore.*;
import nl.utwente.groove.explore.config.*;
import nl.utwente.groove.explore.feature.*;
import nl.utwente.groove.explore.verify.*;
import nl.utwente.groove.grammar.model.GrammarModel;
import nl.utwente.groove.graph.*;
import nl.utwente.groove.lts.*;
import nl.utwente.groove.verify.*;
import nl.utwente.groove.util.Randomness;

/** G03.4d: native closed-GTS LTL, passive product evidence and isolated API probes. */
public class ModernLtl extends ModernBfs {
    static final String[][] CELLS={
        {"LTL-01","G !twoLeaders"},{"LTL-02","F hasLeader"},
        {"LTL-03","GF hasLeader"},{"LTL-04","G (!hasLeader | G hasLeader)"},
        {"LTL-05","G (!hasLeader | hasMsg | X hasMsg)"},
        {"DX-LTL-01","G !hasLeader"},
        {"DX-LTL-02","GF (hasLeader | hasMsg)"}
    };
    static final String[] ATOMS={"hasLeader","hasMsg","twoLeaders"};
    static final int PRODUCT_STATE_CAP=50000, PRODUCT_EDGE_CAP=500000;
    static String pid(ProductState s){return s.getGraphState().getNumber()+":"+s.getBuchiLocation().getNumber();}
    static String edgeId(GraphTransition e,Map<GraphTransition,Integer> ids){
        if(e==null)return "C";
        need(ids.containsKey(e),"foreign graph occurrence");return Integer.toString(ids.get(e));
    }
    static Set<Proposition> props(GraphState s){
        return s.getTransitions().stream().map(t->Proposition.prop(t.label())).collect(Collectors.toSet());
    }
    static class Trace extends LTLStrategy {
        final String id;
        final List<ProductState> seen=new ArrayList<>();
        final IdentityHashMap<ProductState,Integer> expansions=new IdentityHashMap<>();
        boolean prepared;
        Trace(String id){this.id=id;}
        final ProductListener observer=new ProductListener(){
            public void addUpdate(ProductStateSet set,ProductState s){
                need(seen.size()<PRODUCT_STATE_CAP,"product state cap");seen.add(s);
            }
        };
        @Override protected void prepare(GTS g,GraphState s){
            super.prepare(g,s);prepared=true;
            seen.add(getStartState());getStateSet().addListener(observer);
        }
        @Override protected boolean exploreState(ProductState s){
            int count=expansions.merge(s,1,Integer::sum),before=s.outTransitions().size();
            try{return super.exploreState(s);}
            finally{
                need(s.outTransitions().size()<=PRODUCT_EDGE_CAP,"local product edge cap");
                line("EXPAND",id,pid(s),count,before,s.outTransitions().size());
            }
        }
        @Override public void finish(){
            try{super.finish();}finally{getStateSet().removeListener(observer);}
        }
        void dump(GTS g,Map<GraphTransition,Integer> ids){
            need(prepared,"strategy not prepared");
            ProductState start=getStartState();
            line("P_ROOT",id,pid(start));
            // Traverse actual automaton object, not a second compilation.
            Set<BuchiLocation> locs=Collections.newSetFromMap(new IdentityHashMap<>());
            ArrayDeque<BuchiLocation> q=new ArrayDeque<>();q.add(start.getBuchiLocation());locs.add(q.peek());
            for(;!q.isEmpty();){
                var l=q.remove();line("B_NODE",id,l.getNumber(),l.isAccepting());
                for(var t:l.outTransitions()){
                    int mask=0;
                    for(int i=0;i<8;i++){
                        Set<Proposition> ps=new HashSet<>();
                        for(int j=0;j<3;j++)if((i&(1<<j))!=0)ps.add(Proposition.parse(ATOMS[j]));
                        if(t.isEnabled(ps))mask|=1<<i;
                    }
                    // Verify actual state observations against three-atom truth table.
                    for(GraphState s:g.nodeSet()){
                        Set<Proposition> ps=props(s);int valuation=0;
                        for(int j=0;j<3;j++){final Proposition atom=Proposition.parse(ATOMS[j]);
                            if(ps.stream().anyMatch(atom::matches))valuation|=1<<j;
                        }
                        need(t.isEnabled(ps)==((mask&(1<<valuation))!=0),"native guard/valuation mismatch");
                    }
                    line("B_EDGE",id,l.getNumber(),t.target().getNumber(),mask,enc(t.label().text()));
                    if(locs.add(t.target()))q.add(t.target());
                }
            }
            Set<String> keys=new HashSet<>();int edges=0,closed=0;
            for(ProductState s:seen){
                need(keys.add(pid(s)),"duplicate product identity");
                if(s.isClosed())closed++;
                line("P_NODE",id,pid(s),s.isClosed(),s.colour(),s.getBuchiLocation().isAccepting(),expansions.getOrDefault(s,0));
                for(ProductTransition t:s.outTransitions()){
                    need(++edges<=PRODUCT_EDGE_CAP,"product edge cap");
                    need(t.source()==s,"product source identity");
                    line("P_EDGE",id,pid(s),pid(t.target()),edgeId(t.graphTransition(),ids));
                }
            }
            line("P_CENSUS",id,seen.size(),closed,edges,getStateSet().stateCount(),getStateSet().openStateCount(),hasNext(),isInterrupted());
        }
        ProductTransition nextProbe(ProductState s){return getNextSuccessor(s);}
    }
    static void runFormula(GTS g,Map<GraphTransition,Integer> ids,String id,String formula){
        Randomness.setMasterSeed(20261214L);
        var strategy=new Trace(id);var acceptor=new CycleAcceptor();
        line("LTL_FORMULA",id,enc(formula),20261214);
        try{
            var f=Formula.parse(formula);f.check(g);
            line("LTL_AST",id,enc(ModernCtl.ast(f)),enc(ModernCtl.ast(f.neg())));
            strategy.setProperty(formula);strategy.setAcceptor(acceptor);
            acceptor.prepare(g);strategy.setGTS(g);strategy.setHalt(acceptor::done);
            try{strategy.play();line("LTL_RUN",id,"RETURNED");}
            catch(Exception|AssertionError ex){line("LTL_RUN",id,"EXCEPTION",enc(ex));ex.printStackTrace(System.out);}
            if(strategy.prepared)strategy.dump(g,ids);
            var result=acceptor.getResult();var lasso=result.getLasso();
            line("LTL_RESULT",id,result.isEmpty(),result.getStates().size(),result.getTransitions().size(),lasso!=null,enc(acceptor.getMessage()));
            if(lasso!=null){
                int i=0;for(var e:lasso.prefix())line("LASSO",id,"prefix",i++,edgeId(e,ids));
                i=0;for(var e:lasso.cycle())line("LASSO",id,"cycle",i++,edgeId(e,ids));
            }
        }catch(Exception|AssertionError ex){line("LTL_EXPORT_ERROR",id,enc(ex));ex.printStackTrace(System.out);}
    }
    static void fixtures(GTS g){
        GraphTransition e=g.startState().getTransitions().stream().filter(t->t.getRole()==EdgeRole.BINARY).findFirst().orElseThrow();
        var a=new BuchiLocation(100);var b=new BuchiLocation(101);var c=new BuchiLocation(102);
        var s=new ProductState(e.source(),a);var t=new ProductState(e.target(),b);var u=new ProductState(e.target(),c);
        var x=new ProductTransition(s,e,t);var y=new ProductTransition(s,e,u);
        line("FIXTURE","different-target",x.equals(y),y.equals(x),x.hashCode(),y.hashCode(),x.equals(x),x.equals("not a transition"));
        s.addTransition(x);s.addTransition(x);line("FIXTURE","append-identical",s.outTransitions().size());
        var finalState=g.nodeSet().stream().filter(GraphState::isFinal).findFirst().orElseThrow();
        var p=new ProductState(finalState,a);var q=new ProductState(finalState,b);
        var n=new ProductTransition(p,null,q);var n2=new ProductTransition(p,null,q);
        p.addTransition(n);
        try{line("FIXTURE","null-equals","RETURNED",n.equals(n2));}
        catch(RuntimeException ex){line("FIXTURE","null-equals","EXCEPTION",ex.getClass().getName());}
        try{line("FIXTURE","null-next","RETURNED",new Trace("fixture").nextProbe(p)!=null);}
        catch(RuntimeException ex){line("FIXTURE","null-next","EXCEPTION",ex.getClass().getName());}
        p.setClosed();
        try{
            var method=LTLStrategy.class.getDeclaredMethod("addTransition",ProductState.class,GraphTransition.class,BuchiLocation.class);
            method.setAccessible(true);
            line("FIXTURE","null-closed-lookup","RETURNED",method.invoke(new Trace("fixture"),p,null,b)!=null);
        }catch(InvocationTargetException ex){line("FIXTURE","null-closed-lookup","EXCEPTION",ex.getCause().getClass().getName());}
        catch(ReflectiveOperationException|RuntimeException ex){line("FIXTURE","null-closed-lookup","PROBE_ERROR",enc(ex));}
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
            line("LTL_REFUSED_OPEN",opened);return;
        }
        need(opened==0&&g.getOpenStateCount()==0,"incomplete native frontier");
        line("LTL_BEGIN",start.getNumber(),g.nodeSet().size(),g.edgeSet().size());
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
        
        for(var pair:CELLS){
            runFormula(g,ids,pair[0],pair[1]);
            need(g.nodeSet().size()==states.size()&&g.edgeSet().equals(ids.keySet())&&open(g)==0,"GTS changed during LTL");
            for(GraphState s:states)need(snapshots.get(s).equals(ModernAdmission.snapshot(s.getGraph()))&&
                Status.Flag.KNOWN.reset(status.get(s))==Status.Flag.KNOWN.reset(s.getStatus())&&
                s.isClosed()&&s.isFull()&&!s.isError(),"graph or non-KNOWN status changed during LTL");
        }
        fixtures(g);
        line("LTL_END",states.size(),ids.size(),open(g),c.states,c.edges);
    }
}
