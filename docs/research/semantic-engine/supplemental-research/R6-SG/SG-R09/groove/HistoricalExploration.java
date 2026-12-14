import groove.util.Groove;
import groove.util.Version;
import groove.grammar.*;
import groove.grammar.host.*;
import groove.algebra.AlgebraFamily;
import groove.lts.*;
import groove.match.MatcherFactory;
import java.util.*;
import java.nio.charset.StandardCharsets;

/** G02.3c: native IDs and native closure, no target-count stopping condition. */
public class HistoricalExploration {
    static final int STATE_CAP=1000, APPLICATION_CAP=10000, ROUND_CAP=1000;
    static final String[] QUERIES={"hasLeader","hasMsg","twoLeaders"};
    static final String[] BLOCKED={"del-proc","discard2"};
    static int applications=0, rounds=0;
    static final IdentityHashMap<Object,Integer> frames=new IdentityHashMap<Object,Integer>();
    static int frame(Object f){if(!frames.containsKey(f))frames.put(f,frames.size());return frames.get(f);}
    static String enc(Object x){return Base64.getEncoder().encodeToString(String.valueOf(x).getBytes(StandardCharsets.UTF_8));}
    static void need(boolean b,String why){if(!b)throw new IllegalStateException(why);}
    static void line(Object... fields){StringBuilder s=new StringBuilder();for(Object f:fields){if(s.length()>0)s.append('\t');s.append(f);}System.out.println(s);}
    static List<GraphState> ordered(GTS gts){List<GraphState> s=new ArrayList<GraphState>(gts.nodeSet());s.sort(Comparator.comparingInt(GraphState::getNumber));return s;}
    static void budget(GTS gts){need(gts.nodeSet().size()<=STATE_CAP,"state cap");need(applications<=APPLICATION_CAP,"application cap");}
    static void dump(GTS gts,Grammar grammar,boolean complete) {
        line("BEGIN_EXPORT",gts.startState().getNumber(),gts.nodeSet().size(),gts.edgeSet().size(),applications,rounds,complete);
        for(GraphState s:ordered(gts)){
            HostGraph host=s.getGraph();int id=s.getNumber();
            line("S",id,s.isClosed(),s.isDone(),s.isPresent(),s.isError(),s.isInternalState(),s.isTransient(),s.isAbsent(),frame(s.getPrimeFrame()),frame(s.getActualFrame()),enc(s.getPrimeFrame()),enc(s.getActualFrame()),enc(Arrays.deepToString(s.getPrimeValues())),enc(Arrays.deepToString(s.getActualValues())),s.getStatus(),s.getActualFrame().isTrial());
            for(HostNode n:host.nodeSet()){
                if(n instanceof ValueNode){ValueNode v=(ValueNode)n;line("N",id,n.getNumber(),"VALUE",enc(v.getSort()),enc(v.toJavaValue()),v.getAlgebra()==grammar.getProperties().getAlgebraFamily().getAlgebra(v.getSort()),enc(v));}
                else line("N",id,n.getNumber(),"OBJECT",enc(n.getType().label().text()),"-",true,enc(n));
            }
            for(HostEdge e:host.edgeSet())line("E",id,e.source().getNumber(),e.label().getRole().name(),enc(e.label().text()),e.target().getNumber());
            line("TYPECHECK",id,host.checkTypeConstraints().isEmpty(),enc(host.checkTypeConstraints()));
            for(GraphTransition t:s.getTransitions(GraphTransition.Claz.ANY)){
                boolean property=t.getAction() instanceof Rule&&((Rule)t.getAction()).isProperty();
                line("T",t.source().getNumber(),t.target().getNumber(),t.getAction().getQualName(),property,t instanceof RuleTransition,t.isRealStep(),t.isInternalStep(),t.isPartial(),enc(t.text(true)),enc(t.getKey()));
                if(t instanceof RuleTransition){
                    RuleTransition r=(RuleTransition)t;
                    line("W",id,r.target().getNumber(),r.getAction().getQualName(),enc(r.getEvent().getAnchorMap()),enc(r.getStep()),r.isSymmetry(),enc(r.getProof().getPatternMap()),enc(r.getMorphism()));
                }
            }
            // Independent direct rule census on the executable native host.
            if(complete){
                for(String name:QUERIES){Rule r=grammar.getRule(QualName.name(name));line("Q",id,name,r.getAllMatches(host,null).size());}
                for(String name:BLOCKED){Rule r=grammar.getRule(QualName.name(name));line("D",id,name,r.getMatcher(host.isSimple()).findAll(host,null).size(),r.getAllMatches(host,null).size());}
            }
        }
        line("END_EXPORT",gts.nodeSet().size(),gts.edgeSet().size(),applications,rounds,complete);
    }
    public static void main(String[] args)throws Exception{
        need(Version.getCurrentGrooveVersion().equals("5.7.0"),"binary version");
        need(System.getProperty("java.specification.version").equals("1.8"),"Java 8");
        Grammar grammar=Groove.loadGrammar(args[0]).toGrammar();
        need(grammar.getProperties().getAlgebraFamily()==AlgebraFamily.DEFAULT,"configured algebra");
        need(grammar.getProperties().isCheckDangling()&&grammar.getProperties().isCheckIsomorphism(),"effective properties");
        GTS gts=new GTS(grammar);gts.startState();
        MatcherFactory.instance(gts.isSimple()).setDefaultEngine();
        line("PROFILE",Version.getCurrentGrooveVersion(),System.getProperty("java.version"),grammar.getProperties().getAlgebraFamily(),gts.getRecord().isCollapse(),gts.getRecord().isCheckIso(),STATE_CAP,APPLICATION_CAP,ROUND_CAP);
        need(gts.getRecord().isCollapse()&&gts.getRecord().isCheckIso(),"native strong isomorphism profile");
        boolean complete=false;
        try{
            while(true){
                budget(gts);
                List<GraphState> open=new ArrayList<GraphState>();
                for(GraphState s:ordered(gts))if(!s.isClosed())open.add(s);
                if(open.isEmpty())break;
                need(++rounds<=ROUND_CAP,"round cap");
                int prev=applications, before=gts.nodeSet().size(), closed=0, framesAdvanced=0;
                for(GraphState s:open){
                    if(s.isClosed())continue;
                    need(!s.isError()&&!s.isAbsent()&&!s.isInternalState()&&!s.isTransient(),"unexpected state class "+s);
                    Object frameBefore=s.getActualFrame();
                    List<MatchResult> matches=new ArrayList<MatchResult>(s.getMatches());
                    for(MatchResult m:matches){
                        need(applications<APPLICATION_CAP,"application cap before apply");applications++;
                        RuleTransition t=s.applyMatch(m);
                        line("APPLY",applications,s.getNumber(),t.target().getNumber(),m.getAction().getQualName(),enc(m.getEvent().getAnchorMap()),enc(m.getStep()));
                        budget(gts);
                    }
                    if(s.isClosed())closed++;
                    if(frameBefore!=s.getActualFrame())framesAdvanced++;
                }
                line("ROUND",rounds,gts.nodeSet().size(),applications,closed,framesAdvanced);
                need(applications!=prev||gts.nodeSet().size()!=before||closed!=0||framesAdvanced!=0,"stalled open frontier");
            }
            for(GraphState s:ordered(gts)){
                need(s.isClosed()&&s.isDone()&&s.isPresent()&&!s.isError()&&!s.isAbsent()&&!s.isInternalState()&&!s.isTransient()&&!s.getActualFrame().isTrial(),"incomplete or unexpected final state "+s);
                need(s.getMatches().isEmpty(),"closed state still has matches");
            }
            complete=true;
        } finally {dump(gts,grammar,complete);}
        line("G02.3C_NATIVE_CLOSED",gts.nodeSet().size(),gts.edgeSet().size(),applications,rounds);
    }
}
