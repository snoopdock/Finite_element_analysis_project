import groove.util.Groove;
import groove.util.Version;
import groove.grammar.*;
import groove.grammar.host.*;
import groove.algebra.AlgebraFamily;
import groove.explore.strategy.BFSStrategy;
import groove.explore.result.*;
import groove.lts.*;
import java.util.*;
import java.nio.charset.StandardCharsets;

/** G02.3e: native BFS scheduler, passive bounded event collection. */
public class HistoricalBfs {
    static final int STATE_CAP=1000, EDGE_CAP=10000;
    static final Set<String> PROPS=new TreeSet<String>(Arrays.asList("hasLeader","hasMsg","twoLeaders"));
    static final Set<String> TRANS=new TreeSet<String>(Arrays.asList("create-msg","del-proc","discard","discard2","first-proc","forward","leader"));
    static final IdentityHashMap<Object,Integer> frames=new IdentityHashMap<Object,Integer>();
    static void need(boolean ok,String why){if(!ok)throw new IllegalStateException(why);}
    static String enc(Object x){return Base64.getEncoder().encodeToString(String.valueOf(x).getBytes(StandardCharsets.UTF_8));}
    static void line(Object... fields){StringBuilder s=new StringBuilder();for(Object f:fields){if(s.length()>0)s.append('\t');s.append(f);}System.out.println(s);}
    static int frame(Object f){if(!frames.containsKey(f))frames.put(f,frames.size());return frames.get(f);}
    static int open(GTS g){int n=0;for(GraphState s:g.nodeSet())if(!s.isClosed())n++;return n;}
    static class Census implements GTSListener {
        int states=0,edges=0;
        public void addUpdate(GTS g,GraphState s){line("DISCOVER",++states,s.getNumber());need(states<=STATE_CAP,"state event cap");}
        public void addUpdate(GTS g,GraphTransition t){
            need(++edges<=EDGE_CAP,"transition event cap");need(t instanceof RuleTransition,"unexpected recipe");
            RuleTransition r=(RuleTransition)t;
            line("BFS_EVENT",edges,r.source().getNumber(),r.target().getNumber(),r.getAction().getQualName(),enc(r.getEvent().getAnchorMap()),enc(r.getStep()));
        }
    }
    public static void main(String[] args)throws Exception{
        need(args.length==2&&(args[1].equals("complete")||args[1].equals("bounded")),"mode");
        need(Version.getCurrentGrooveVersion().equals("5.7.0"),"binary version");
        need(System.getProperty("java.specification.version").equals("1.8"),"Java 8");
        Grammar grammar=Groove.loadGrammar(args[0]).toGrammar();
        need(grammar.getProperties().getAlgebraFamily()==AlgebraFamily.DEFAULT,"configured algebra");
        need(grammar.getProperties().isCheckDangling()&&grammar.getProperties().isCheckIsomorphism(),"effective properties");
        Set<String> active=new TreeSet<String>();for(Rule r:grammar.getAllRules()){
            String name=r.getQualName().toString();need(active.add(name),"duplicate rule");need(r.isProperty()==PROPS.contains(name),"rule role");
        }
        Set<String> expected=new TreeSet<String>(PROPS);expected.addAll(TRANS);need(active.equals(expected),"active rules");
        GTS g=new GTS(grammar);Census c=new Census();g.addLTSListener(c);GraphState start=g.startState();
        need(g.getRecord().isCollapse()&&g.getRecord().isCheckIso(),"native strong isomorphism profile");
        boolean bounded=args[1].equals("bounded");
        Acceptor a=bounded?AnyStateAcceptor.PROTOTYPE.newAcceptor(1):NoStateAcceptor.INSTANCE.newAcceptor(0);
        BFSStrategy bfs=new BFSStrategy();bfs.setGTS(g);bfs.setAcceptor(a);
        line("BFS_PROFILE",Version.getCurrentGrooveVersion(),System.getProperty("java.version"),grammar.getProperties().getAlgebraFamily(),g.getRecord().isCollapse(),g.getRecord().isCheckIso(),STATE_CAP,EDGE_CAP,a.getClass().getSimpleName(),a.getBound());
        bfs.play();
        line("BFS_STOP",bfs.hasNext(),bfs.isInterrupted(),a.done(),a.getResult().size(),g.nodeSet().size(),g.edgeSet().size(),open(g));
        if(bounded){need(a.done()&&!bfs.isInterrupted()&&bfs.hasNext()&&open(g)>0,"early-stop control failed");line("BFS_BOUNDED_REJECTED");return;}
        need(!a.done()&&a.getBound()==0&&a.getResult().isEmpty()&&!bfs.hasNext()&&!bfs.isInterrupted()&&open(g)==0,"incomplete native frontier");
        need(c.states==g.nodeSet().size()&&c.edges==g.edgeSet().size(),"listener inventory");
        line("BFS_BEGIN",start.getNumber(),c.states,c.edges,c.edges,c.states);
        List<GraphState> states=new ArrayList<GraphState>(g.nodeSet());states.sort(Comparator.comparingInt(GraphState::getNumber));
        for(GraphState s:states){
            need(s.isClosed()&&s.isDone()&&s.isPresent()&&!s.isError()&&!s.isAbsent()&&!s.isInternalState()&&!s.isTransient()&&!s.getActualFrame().isTrial(),"state status");
            need(s.getMatches().isEmpty(),"residual native matches");
            HostGraph host=s.getGraph();int id=s.getNumber();
            line("S",id,s.isClosed(),s.isDone(),s.isPresent(),s.isError(),s.isInternalState(),s.isTransient(),s.isAbsent(),frame(s.getPrimeFrame()),frame(s.getActualFrame()),enc(s.getPrimeFrame()),enc(s.getActualFrame()),enc(Arrays.deepToString(s.getPrimeValues())),enc(Arrays.deepToString(s.getActualValues())),s.getStatus(),s.getActualFrame().isTrial());
            for(HostNode n:host.nodeSet()){
                if(n instanceof ValueNode){ValueNode v=(ValueNode)n;line("N",id,n.getNumber(),"VALUE",enc(v.getSort()),enc(v.toJavaValue()),v.getAlgebra()==grammar.getProperties().getAlgebraFamily().getAlgebra(v.getSort()),enc(v));}
                else line("N",id,n.getNumber(),"OBJECT",enc(n.getType().label().text()),"-",true,enc(n));
            }
            for(HostEdge e:host.edgeSet())line("E",id,e.source().getNumber(),e.label().getRole().name(),enc(e.label().text()),e.target().getNumber());
            line("TYPECHECK",id,host.checkTypeConstraints().isEmpty(),enc(host.checkTypeConstraints()));
            for(GraphTransition t:s.getTransitions(GraphTransition.Claz.ANY)){
                need(t instanceof RuleTransition,"unexpected recipe");RuleTransition r=(RuleTransition)t;
                line("T",id,t.target().getNumber(),t.getAction().getQualName(),((Rule)t.getAction()).isProperty(),true,t.isRealStep(),t.isInternalStep(),t.isPartial(),enc(t.text(true)),enc(t.getKey()));
                line("W",id,r.target().getNumber(),r.getAction().getQualName(),enc(r.getEvent().getAnchorMap()),enc(r.getStep()),r.isSymmetry(),enc(r.getProof().getPatternMap()),enc(r.getMorphism()));
            }
            for(String name:PROPS){Rule r=grammar.getRule(QualName.name(name));line("Q",id,name,r.getAllMatches(host,null).size());}
            for(String name:TRANS){Rule r=grammar.getRule(QualName.name(name));line("C",id,name,r.getAllMatches(host,null).size());}
            for(String name:Arrays.asList("del-proc","discard2")){Rule r=grammar.getRule(QualName.name(name));line("D",id,name,r.getMatcher(host.isSimple()).findAll(host,null).size(),r.getAllMatches(host,null).size());}
        }
        need(c.states==g.nodeSet().size()&&c.edges==g.edgeSet().size()&&open(g)==0,"export changed GTS");
        line("BFS_END",c.states,c.edges,c.edges,c.states);line("G02.3E_NATIVE_CLOSED",c.states,c.edges);
    }
}
