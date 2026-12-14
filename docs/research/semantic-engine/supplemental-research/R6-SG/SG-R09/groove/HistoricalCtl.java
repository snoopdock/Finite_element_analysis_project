import groove.util.Groove;
import groove.util.Version;
import groove.grammar.*;
import groove.grammar.host.*;
import groove.algebra.AlgebraFamily;
import groove.graph.*;
import groove.graph.plain.*;
import groove.explore.strategy.BFSStrategy;
import groove.explore.result.*;
import groove.explore.util.LTSLabels.Flag;
import groove.lts.*;
import groove.verify.*;
import java.util.*;
import java.nio.file.*;
import java.nio.charset.StandardCharsets;

/** G02.4c: native CTLMarker. Offline replay and live GTS are distinct modes. */
public class HistoricalCtl {
    static final String[] FORMULAS={"AG !twoLeaders","AG EF hasLeader","AF hasLeader","EG !hasLeader","AG (!hasLeader | AG hasLeader)","AG (!hasLeader | hasMsg | AX hasMsg)"};
    static final String[] ATOMS={"hasLeader","hasMsg","twoLeaders"};
    static final int STATE_CAP=1000, EDGE_CAP=10000;
    static void need(boolean ok,String why){if(!ok)throw new IllegalStateException(why);}
    static String enc(Object x){return Base64.getEncoder().encodeToString(String.valueOf(x).getBytes(StandardCharsets.UTF_8));}
    static void line(Object... fields){StringBuilder b=new StringBuilder();for(Object x:fields){if(b.length()>0)b.append('\t');b.append(x);}System.out.println(b);}
    static class Facade implements CTLModelChecker.Model {
        final List<Node> nodes; final Map<Node,Integer> ix=new HashMap<>(); final Node start; final Graph graph;
        Facade(Graph graph,Collection<? extends Node> nodes,Node start){this.graph=graph;this.nodes=new ArrayList<>(nodes);this.nodes.sort(Comparator.comparingInt(Node::getNumber));this.start=start;for(int i=0;i<this.nodes.size();i++)ix.put(this.nodes.get(i),i);need(ix.containsKey(start)&&ix.size()==nodes.size(),"node identity");}
        public int nodeCount(){return nodes.size();} public Set<? extends Node> nodeSet(){return new LinkedHashSet<>(nodes);}
        public Set<? extends Edge> outEdgeSet(Node n){return n instanceof GraphState?((GraphState)n).getTransitions():graph.outEdgeSet(n);}
        public boolean isSpecial(Node n,Flag flag){return flag==Flag.START&&n.equals(start);}
        public int nodeIndex(Node n){return ix.get(n);} public Flag getFlag(String label){return null;}
    }
    static CTLMarker marker(Facade m,String formula)throws Exception{return new CTLMarker(Formula.parse(Logic.CTL,formula).toCtlFormula(),m);}
    static void mark(Facade m,String id,String f)throws Exception{
        CTLMarker x=marker(m,f); int count=0;
        for(Node n:m.nodes){boolean v=x.hasValue(n,true);need(x.hasValue(n,false)!=v,"noncomplementary marking");if(v)count++;line("MARK",id,n.getNumber(),v);}
        need(count==x.getCount(true),"native marking count");line("VERDICT",id,enc(f),x.hasValue(m.start,true),count);
    }
    static void controls(Facade m)throws Exception{
        for(boolean p:new boolean[]{false,true})for(boolean q:new boolean[]{false,true})for(String op:new String[]{"->","<-","<->"}){
            String f=p+" "+op+" "+q;boolean truth=op.equals("->")?(!p||q):op.equals("<-")?(!q||p):p==q;
            String safe=op.equals("->")?"!"+p+" | "+q:op.equals("<-")?"!"+q+" | "+p:"("+p+" & "+q+") | (!"+p+" & !"+q+")";
            CTLMarker x=marker(m,f),y=marker(m,safe);boolean actual=x.hasValue(m.start,true);for(Node n:m.nodes){need(x.hasValue(n,true)==actual,"constant formula not constant");need(y.hasValue(n,true)==truth,"safe Boolean failed");}
            line("BOOL",enc(f),truth,actual,op.equals("<->")||(p||q),enc(safe),y.hasValue(m.start,true));
        }
        for(String f:new String[]{"AG (", "F hasLeader"}){boolean rejected=false;try{marker(m,f);}catch(groove.util.parse.FormatException e){rejected=true;}need(rejected,"invalid formula accepted");line("REJECT",enc(f));}
    }
    static void runChecks(Facade m)throws Exception{controls(m);for(String a:ATOMS)mark(m,"ATOM-"+a,a);for(int i=0;i<FORMULAS.length;i++)mark(m,String.format("CTL-%02d",i+1),FORMULAS[i]);}
    static void replay(String file)throws Exception{
        PlainGraph g=new PlainGraph("archived",GraphRole.LTS);Map<Integer,PlainNode> map=new TreeMap<>();
        int start=-1;for(String l:Files.readAllLines(Paths.get(file),StandardCharsets.UTF_8)){String[] p=l.split("\t",-1);if(p[0].equals("S")){int i=Integer.parseInt(p[1]);need(!map.containsKey(i),"duplicate state");PlainNode n=new PlainNode(i);g.addNode(n);map.put(i,n);}else if(p[0].equals("START"))start=Integer.parseInt(p[1]);else if(p[0].equals("E")){PlainNode a=map.get(Integer.parseInt(p[1])),b=map.get(Integer.parseInt(p[2]));need(a!=null&&b!=null,"edge endpoint");String label=new String(Base64.getDecoder().decode(p[3]),StandardCharsets.UTF_8);need(g.addEdge(PlainEdge.createEdge(a,label,b)),"duplicate replay edge");}else throw new IllegalStateException("record");}
        need(g.nodeSet().size()<=STATE_CAP&&g.edgeSet().size()<=EDGE_CAP,"replay caps");g.setFixed();line("MODE","ARCHIVE_REPLAY",Version.getCurrentGrooveVersion(),System.getProperty("java.version"));line("MODEL",start,g.nodeSet().size(),g.edgeSet().size());runChecks(new Facade(g,g.nodeSet(),map.get(start)));line("COMPLETE","ARCHIVE_REPLAY");
    }
    static class Budget implements GTSListener {int states,edges;public void addUpdate(GTS g,GraphState s){need(++states<=STATE_CAP,"state cap");}public void addUpdate(GTS g,GraphTransition t){need(++edges<=EDGE_CAP,"edge cap");}}
    static void live(String gps)throws Exception{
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
        runChecks(new Facade(g,g.getStates(),start));need(g.getOpenStateCount()==0&&budget.states==g.nodeSet().size()&&budget.edges==g.edgeSet().size(),"GTS mutated during check");line("COMPLETE","LIVE_GTS");
    }
    public static void main(String[] args)throws Exception{need(Version.getCurrentGrooveVersion().equals("5.7.0"),"version");need(args.length==2,"usage: replay|live path");if(args[0].equals("replay"))replay(args[1]);else if(args[0].equals("live"))live(args[1]);else throw new IllegalArgumentException("mode");}
}
