import groove.util.Groove;
import groove.util.Version;
import groove.grammar.*;
import groove.grammar.host.*;
import groove.algebra.AlgebraFamily;
import groove.graph.EdgeRole;
import groove.explore.strategy.*;
import groove.explore.result.*;
import groove.explore.ExploreResult;
import groove.lts.*;
import groove.verify.*;
import gov.nasa.ltl.graph.Literal;
import java.util.*;
import java.util.stream.Collectors;

/** G02.4d: native LTL search, with read-only product evidence export. */
public class HistoricalLtl extends HistoricalCtl {
    static final String[] LTL={"G !twoLeaders","F hasLeader","GF hasLeader","G (!hasLeader | G hasLeader)","G (!hasLeader | hasMsg | X hasMsg)","G !hasLeader"};
    static final int PRODUCT_CAP=10000, PRODUCT_EDGE_CAP=100000;
    static class Observed extends LTLStrategy {
        int steps;
        final CycleAcceptor observedAcceptor;
        Observed(CycleAcceptor acceptor){this.observedAcceptor=acceptor;}
        @Override public GraphState doNext() throws InterruptedException {
            ProductState p=getNextState();need(p!=null,"missing next product state");
            boolean closed=p.isClosed();
            List<ProductTransition> before=new ArrayList<>(p.outTransitions());
            GraphState s=super.doNext();
            need(++steps<=PRODUCT_CAP&&getStateSet().stateCount()<=PRODUCT_CAP&&ProductTransition.getTransitionCount()<=PRODUCT_EDGE_CAP,"product budget");
            List<ProductTransition> after=p.outTransitions();
            need(s==p.getGraphState()&&after.size()>=before.size(),"expansion identity or append size");
            for(int i=0;i<before.size();i++)need(before.get(i)==after.get(i),"stored edge replaced during expansion");
            line("STEP",steps,p.getGraphState().getNumber(),p.getBuchiLocation().getNumber(),closed,before.size(),after.size(),observedAcceptor.done());
            for(int i=before.size();i<after.size();i++){
                ProductTransition t=after.get(i);ProductState q=t.target();GraphTransition e=t.graphTransition();
                need(t.source()==p,"append source");
                if(e==null)need(p.getGraphState()==q.getGraphState(),"append completion endpoint");
                else need(e.getRole()==EdgeRole.BINARY&&e.source()==p.getGraphState()&&e.target()==q.getGraphState(),"append progression");
                line("APPEND",steps,q.getGraphState().getNumber(),q.getBuchiLocation().getNumber(),e==null?"@completion":e.getAction().getQualName());
            }
            return s;
        }
        ProductState root(){return getStartState();}
        int count(){return getStateSet().stateCount();}
        int open(){return getStateSet().openStateCount();}
    }
    static Set<Proposition> propositions(GraphState s){
        Set<Proposition> result=new HashSet<>();
        for(GraphTransition t:s.getTransitions()){
            List<Proposition.Arg> args=Arrays.stream(t.label().getArguments()).map(a->a instanceof ValueNode?Proposition.Arg.arg(((ValueNode)a).toTerm()):Proposition.Arg.arg(a.toString())).collect(Collectors.toList());
            result.add(Proposition.prop(t.getAction().getQualName(),args));
        }return result;
    }
    static void exportProduct(Observed ltl,GTS g,CycleAcceptor acceptor){
        ProductState root=ltl.root();BuchiLocation begin=root.getBuchiLocation();
        Map<Integer,BuchiLocation> locations=new TreeMap<>();List<BuchiLocation> todo=new ArrayList<>();todo.add(begin);locations.put(begin.getNumber(),begin);
        List<BuchiTransition> automaton=new ArrayList<>();
        for(int i=0;i<todo.size();i++){
            BuchiLocation b=todo.get(i);line("B",b.getNumber(),b.isAccepting());
            for(BuchiTransition t:b.outTransitions()){
                BuchiLocation q=t.target();if(!locations.containsKey(q.getNumber())){locations.put(q.getNumber(),q);todo.add(q);}else need(locations.get(q.getNumber())==q,"Buchi identity");
                int edge=automaton.size();automaton.add(t);line("A",edge,b.getNumber(),q.getNumber(),enc(t.label().text()));
                for(Literal<Proposition> lit:t.label().guard()){
                    Proposition p=lit.getAtom();need(p.getId()!=null&&Arrays.asList(ATOMS).contains(p.getId().toString()),"unsupported guard atom "+p);line("L",edge,p.getId(),lit.isNegated());
                }
            }
        }
        need(todo.size()<=100&&automaton.size()<=1000,"automaton export cap");
        for(GraphState s:g.getStates()){
            Set<Proposition> props=propositions(s);
            for(int i=0;i<automaton.size();i++)line("G",s.getNumber(),i,automaton.get(i).isEnabled(props));
        }
        Map<ProductState,Integer> ids=new IdentityHashMap<>();List<ProductState> seen=new ArrayList<>();ids.put(root,0);seen.add(root);int count=0;
        for(int i=0;i<seen.size();i++){
            ProductState p=seen.get(i);line("P",i,p.getGraphState().getNumber(),p.getBuchiLocation().getNumber(),p.isClosed(),p.colour());
            for(ProductTransition t:p.outTransitions()){
                need(t.source()==p,"product edge source");ProductState q=t.target();if(!ids.containsKey(q)){ids.put(q,seen.size());seen.add(q);}
                GraphTransition e=t.graphTransition();if(e==null){need(p.getGraphState()==q.getGraphState(),"completion endpoint");line("X",i,ids.get(q),"@completion");}
                else{need(e.getRole()==EdgeRole.BINARY&&e.source()==p.getGraphState()&&e.target()==q.getGraphState(),"product progression");line("X",i,ids.get(q),e.getAction().getQualName());}
                need(++count<=PRODUCT_EDGE_CAP&&seen.size()<=PRODUCT_CAP,"product export cap");
            }
        }
        need(seen.size()==ltl.count(),"incomplete native product export");
        ExploreResult result=acceptor.getResult();int i=0;for(GraphState s:result.getStates())line("RS",i++,s.getNumber());i=0;for(GraphTransition t:result.getTransitions())line("RT",i++,t.source().getNumber(),t.target().getNumber(),t.getAction().getQualName(),t.getRole().name());
        line("PRODUCT",0,begin.getNumber(),ltl.count(),count,ltl.open(),ltl.steps,ltl.hasNext(),ltl.isInterrupted(),acceptor.done(),result.size());
    }
    static void checkLtl(GTS g,int index){
        CycleAcceptor a=CycleAcceptor.PROTOTYPE.newAcceptor(1);Observed ltl=new Observed(a);ltl.setProperty(LTL[index]);ltl.setGTS(g);ltl.setAcceptor(a);line("FORMULA",index+1,enc(LTL[index]));ltl.play();
        need(!ltl.isInterrupted()&&!Thread.currentThread().isInterrupted(),"interrupted LTL");need(a.done()?!a.getResult().isEmpty():(!ltl.hasNext()&&ltl.open()==0&&a.getResult().isEmpty()),"ambiguous search stop");
        exportProduct(ltl,g,a);line("MESSAGE",enc(ltl.getMessage()));
    }
    static void live(String gps,int index)throws Exception{
        need(System.getProperty("java.specification.version").equals("1.8"),"live requires Java8");Grammar grammar=Groove.loadGrammar(gps).toGrammar();need(grammar.getProperties().getAlgebraFamily()==AlgebraFamily.DEFAULT&&grammar.getProperties().isCheckDangling()&&grammar.getProperties().isCheckIsomorphism(),"execution profile");
        GTS g=new GTS(grammar);Budget budget=new Budget();g.addLTSListener(budget);GraphState start=g.startState();need(g.getRecord().isCollapse()&&g.getRecord().isCheckIso(),"collapse profile");
        BFSStrategy bfs=new BFSStrategy();Acceptor a=NoStateAcceptor.INSTANCE.newAcceptor(0);bfs.setGTS(g);bfs.setAcceptor(a);bfs.play();
        need(!bfs.hasNext()&&!bfs.isInterrupted()&&!a.done()&&a.getResult().isEmpty()&&g.getOpenStateCount()==0&&budget.states==g.nodeSet().size()&&budget.edges==g.edgeSet().size(),"closure");
        line("MODE","LIVE_GTS",Version.getCurrentGrooveVersion(),System.getProperty("java.version"));line("MODEL",start.getNumber(),g.nodeSet().size(),g.edgeSet().size());line("CLOSURE",bfs.hasNext(),bfs.isInterrupted(),a.done(),g.getOpenStateCount(),budget.states,budget.edges);
        for(GraphState s:g.nodeSet()){
            need(s.isClosed()&&s.isDone()&&s.isPresent()&&!s.isError()&&!s.isAbsent()&&!s.isInternalState()&&!s.isTransient()&&!s.getActualFrame().isTrial()&&s.getMatches().isEmpty(),"state status");
            need(s.getGraph().checkTypeConstraints().isEmpty(),"type check");int id=s.getNumber();line("S",id,enc(s.getPrimeFrame()),enc(s.getActualFrame()),enc(Arrays.deepToString(s.getPrimeValues())),enc(Arrays.deepToString(s.getActualValues())));
            for(HostNode n:s.getGraph().nodeSet())if(n instanceof ValueNode){ValueNode v=(ValueNode)n;line("N",id,n.getNumber(),"VALUE",enc(v.getSort()),enc(v.toJavaValue()),v.getAlgebra()==grammar.getProperties().getAlgebraFamily().getAlgebra(v.getSort()),enc(v));}else line("N",id,n.getNumber(),"OBJECT",enc(n.getType().label().text()),"-",true,enc(n));
            for(HostEdge e:s.getGraph().edgeSet())line("E",id,e.source().getNumber(),e.label().getRole().name(),enc(e.label().text()),e.target().getNumber());
            need(s.getTransitions().size()==s.getTransitions(GraphTransition.Claz.ANY).size(),"nonreal edge");
            for(GraphTransition t:s.getTransitions()){need(t instanceof RuleTransition&&t.isRealStep()&&!t.isPartial()&&!t.isInternalStep(),"transition class");line("T",id,t.target().getNumber(),t.getAction().getQualName(),((Rule)t.getAction()).isProperty(),t.getRole().name(),enc(t.label().text()));}
            for(String atom:ATOMS)line("Q",id,atom,grammar.getRule(QualName.name(atom)).getAllMatches(s.getGraph(),null).size());
        }
        checkLtl(g,index);need(g.getOpenStateCount()==0&&budget.states==g.nodeSet().size()&&budget.edges==g.edgeSet().size(),"GTS mutated during LTL check");line("COMPLETE","LIVE_GTS");
    }
    public static void main(String[] args)throws Exception{need(Version.getCurrentGrooveVersion().equals("5.7.0"),"version");need(args.length==2,"usage: grammar formula-index");int index=Integer.parseInt(args[1])-1;need(index>=0&&index<LTL.length,"formula index");live(args[0],index);}
}
