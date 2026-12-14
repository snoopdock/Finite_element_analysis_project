import groove.util.Groove;
import groove.util.Version;
import groove.grammar.*;
import groove.grammar.model.*;
import groove.grammar.host.*;
import groove.grammar.type.*;
import groove.graph.EdgeRole;
import groove.transform.*;
import groove.lts.*;
import java.util.*;

/** G02.2: bounded historical grammar admission, not exhaustive verification. */
public class HistoricalAdmission {
    static int checks=0, applications=0;
    static Grammar grammar;
    static final int CAP=200;
    static void require(boolean ok,String msg) {
        if(!ok) throw new IllegalStateException(msg);
        checks++; System.out.println("CHECK\t"+msg);
    }
    static Set<String> rows(String... items){return new TreeSet<String>(Arrays.asList(items));}
    static Set<String> change(Set<String> old,String[] removed,String... added){
        Set<String> r=new TreeSet<String>(old);
        for(String x:removed) if(!r.remove(x))throw new IllegalArgumentException("missing expected row "+x);
        for(String x:added) if(!r.add(x))throw new IllegalArgumentException("duplicate expected row "+x);
        return r;
    }
    static Rule rule(String name){Rule r=grammar.getRule(QualName.name(name));if(r==null)throw new IllegalStateException("missing active rule "+name);return r;}
    static int number(HostGraph h,HostNode n,String label){
        List<HostNode> targets=new ArrayList<HostNode>();
        for(HostEdge e:h.outEdgeSet(n))if(e.label().text().equals(label)&&e.label().getRole()==EdgeRole.BINARY)targets.add(e.target());
        if(targets.size()!=1||!(targets.get(0) instanceof ValueNode))throw new IllegalStateException("attribute "+label+" on "+n);
        Object value=((ValueNode)targets.get(0)).toJavaValue();
        if(!(value instanceof Integer))throw new IllegalStateException("not Java integer: "+value);
        return (Integer)value;
    }
    static Set<String> project(HostGraph h){
        if(!h.checkTypeConstraints().isEmpty())throw new IllegalStateException("type constraints: "+h.checkTypeConstraints());
        Map<HostNode,String> ids=new HashMap<HostNode,String>(); Set<String> r=rows();
        for(HostNode n:h.nodeSet())if(!(n instanceof ValueNode)){
            String t=n.getType().label().text(); String id;
            if(t.equals("Proc"))id="P"+number(h,n,"nr");
            else if(t.equals("Msg"))id="M"+number(h,n,"nr");
            else if(t.equals("Counter"))id="C";
            else throw new IllegalStateException("unexpected object type "+t);
            if(ids.containsValue(id))throw new IllegalStateException("duplicate semantic id "+id);
            ids.put(n,id); r.add(id);
            if(id.equals("C"))r.add("C:count="+number(h,n,"count"));
        }
        for(HostEdge e:h.edgeSet()){
            String a=ids.get(e.source()), b=ids.get(e.target()), l=e.label().text();
            if(a==null)throw new IllegalStateException("edge from value node "+e);
            String row;
            if(e.label().getRole()==EdgeRole.FLAG){if(!e.source().equals(e.target())||!a.startsWith("P")||!(l.equals("follower")||l.equals("leader")))throw new IllegalStateException("unexpected flag "+e); row=a+":"+l;}
            else if(e.label().getRole()==EdgeRole.NODE_TYPE){if(!e.source().equals(e.target())||!l.equals(e.source().getType().label().text()))throw new IllegalStateException("unexpected type loop "+e);continue;}
            else if(l.equals("nr")||l.equals("count")){
                if(!(e.target() instanceof ValueNode)||!(l.equals("count")?a.equals("C"):!a.equals("C")))throw new IllegalStateException("unexpected attribute edge "+e); continue;
            }else{
                if(b==null||!a.startsWith("P")||!(l.equals("next")&&b.startsWith("P")||l.equals("has")&&b.startsWith("M")))throw new IllegalStateException("unexpected relation "+e);
                row=a+">"+l+">"+b;
            }
            if(!r.add(row))throw new IllegalStateException("duplicate semantic row "+row);
        }
        return r;
    }
    static void dump(String label,HostGraph h){
        System.out.println("GRAPH\t"+label+"\t"+project(h));
        List<String> raw=new ArrayList<String>();
        for(HostNode n:h.nodeSet())raw.add("node "+n.getNumber()+" "+n.getType().label().toParsableString()+(n instanceof ValueNode?" value="+((ValueNode)n).getSymbol():""));
        for(HostEdge e:h.edgeSet())raw.add("edge "+e.source().getNumber()+" "+e.label().toParsableString()+" "+e.target().getNumber());
        Collections.sort(raw);for(String s:raw)System.out.println("RAW\t"+label+"\t"+s);
    }
    static List<HostGraph> targets(String label,HostGraph h,String name){
        List<HostGraph> result=new ArrayList<HostGraph>();
        Collection<Proof> matches=rule(name).getAllMatches(h,null);
        System.out.println("MATCHES\t"+label+"\t"+name+"\t"+matches.size());
        for(Proof p:matches){
            if(++applications>CAP)throw new IllegalStateException("application budget exceeded");
            RuleApplication app=new RuleApplication(p.newEvent(new groove.transform.Record(grammar,h.getFactory())),h);
            HostGraph t=app.getTarget(); project(t);result.add(t);
            System.out.println("WITNESS\t"+label+"\t"+name+"\t"+p.getPatternMap()+"\t"+app.getMorphism()+"\t"+project(t));
        }
        return result;
    }
    static HostGraph select(String label,HostGraph h,String name,Set<String> expected){
        Set<String> source=project(h);List<HostGraph> matches=new ArrayList<HostGraph>();
        for(HostGraph t:targets(label,h,name))if(project(t).equals(expected))matches.add(t);
        require(matches.size()==1,label+" exactly one expected projected successor");
        require(project(h).equals(source),label+" source unchanged");
        HostGraph t=matches.get(0);dump(label,t);return t;
    }
    static void count(HostGraph h,String name,int expected){
        int n=rule(name).getAllMatches(h,null).size();System.out.println("OBSERVE\t"+name+"\t"+n);
        require(n==expected,name+" expected match count "+expected);
    }
    static void census(HostGraph h,String name,Set<Set<String>> expected){
        List<HostGraph> ts=targets("census",h,name);Set<Set<String>> actual=new HashSet<Set<String>>();for(HostGraph t:ts)actual.add(project(t));
        require(actual.equals(expected)&&ts.size()==expected.size(),name+" complete projected match census for selected state");
    }
    static Set<Set<String>> createExpected(Set<String> s,int... nums){Set<Set<String>> all=new HashSet<Set<String>>();for(int i:nums)all.add(change(s,new String[]{},"M"+i,"P"+i+">has>M"+i));return all;}
    static Set<String> deleted(Set<String> s,int pred,int victim,int succ){return change(s,new String[]{"P"+pred+">next>P"+victim,"P"+victim+">next>P"+succ,"P"+victim,"P"+victim+":follower"},"P"+pred+">next>P"+succ);}
    public static void main(String[] args)throws Exception{
        System.out.println("VERSION\t"+Version.getCurrentGrooveVersion()+"\t"+System.getProperty("java.version"));
        require(Version.getCurrentGrooveVersion().equals("5.7.0"),"native stable version");
        require(System.getProperty("java.specification.version").equals("1.8"),"Java 8");
        GrammarModel model=Groove.loadGrammar(args[0]);System.out.println("PARSE_ERRORS\t"+model.getErrors());
        require(!model.hasErrors(),"grammar parse");grammar=model.toGrammar();
        System.out.println("ACTIVE_HOST\t"+model.getActiveNames(ResourceKind.HOST));System.out.println("ACTIVE_TYPE\t"+model.getActiveNames(ResourceKind.TYPE));
        require(model.getActiveNames(ResourceKind.HOST).equals(Collections.singleton(QualName.name("start-4"))),"selected start-4");
        require(model.getActiveNames(ResourceKind.TYPE).equals(Collections.singleton(QualName.name("type"))),"selected type graph");
        GrammarProperties props=grammar.getProperties();
        System.out.println("PROPERTIES\t"+props+"\tinjective="+props.isInjective()+"\tdangling="+props.isCheckDangling()+"\talgebra="+props.getAlgebraFamily()+"\tiso="+props.isCheckIsomorphism()+"\tcontrol="+model.getActiveNames(ResourceKind.CONTROL));
        require(props.isCheckDangling(),"effective dangling check");
        Set<String> active=rows(),all=rows();for(QualName n:model.getNames(ResourceKind.RULE)){RuleModel rm=model.getRuleModel(n);all.add(n.toString());System.out.println("RULE_MODEL\t"+n+"\t"+rm.isEnabled()+"\t"+rm.getRole()+"\tinjective="+rm.isInjective());}
        require(all.equals(rows("add-proc","create-msg","del-proc","discard","discard2","first-proc","forward","hasLeader","hasMsg","leader","twoLeaders")),"all eleven rule resources");
        for(Rule r:grammar.getAllRules()){active.add(r.getQualName().toString());System.out.println("RULE\t"+r.getQualName()+"\t"+r.getRole()+"\t"+r.getCondition().isInjective()+"\t"+r.getPriority());}
        require(active.equals(rows("create-msg","del-proc","discard","discard2","first-proc","forward","hasLeader","hasMsg","leader","twoLeaders")),"active rules exclude add-proc");
        for(String n:new String[]{"hasLeader","hasMsg","twoLeaders"})require(rule(n).isProperty(),n+" is property");
        for(String n:new String[]{"create-msg","del-proc","discard","discard2","first-proc","forward","leader"})require(!rule(n).isProperty(),n+" is transformer");
        TypeGraph type=grammar.getTypeGraph();for(TypeNode n:type.nodeSet())System.out.println("TYPE_NODE\t"+n.label().toParsableString());
        for(TypeEdge e:type.edgeSet())System.out.println("TYPE_EDGE\t"+e.source().label().toParsableString()+"\t"+e.label().toParsableString()+"\t"+e.target().label().toParsableString());
        require(!type.isImplicit()&&type.getNode("type:Proc")!=null&&type.getNode("type:Msg")!=null&&type.getNode("type:Counter")!=null,"explicit type carrier");
        HostGraph start=grammar.getStartGraph();dump("start",start);
        Set<String> s=rows("C","C:count=4","P1","P2","P3","P4","P1:follower","P2:follower","P3:follower","P4:follower","P1>next>P2","P2>next>P3","P3>next>P4","P4>next>P1");
        require(project(start).equals(s),"exact initial projected ring");
        for(String n:new String[]{"first-proc","forward","discard","discard2","leader","hasLeader","hasMsg","twoLeaders"})count(start,n,0);
        census(start,"create-msg",createExpected(s,1,2,3,4));
        Set<Set<String>> dels=new HashSet<Set<String>>();for(int i=1;i<=4;i++)dels.add(deleted(s,(i+2)%4+1,i,i%4+1));census(start,"del-proc",dels);
        Set<String> s2=change(s,new String[]{},"M2","P2>has>M2");HostGraph h=select("create2",start,"create-msg",s2);count(h,"hasMsg",1);
        census(h,"create-msg",createExpected(s2,1,3,4));dels=new HashSet<Set<String>>();for(int i:new int[]{1,3,4})dels.add(deleted(s2,(i+2)%4+1,i,i%4+1));census(h,"del-proc",dels);
        Set<String> s3=change(s2,new String[]{"P2>has>M2"},"P3>has>M2");h=select("forward2-to3",h,"forward",s3);census(h,"create-msg",createExpected(s3,1,3,4));
        Set<String> s4=change(s3,new String[]{"P3>has>M2"},"P4>has>M2");h=select("forward2-to4",h,"forward",s4);
        count(h,"forward",0);count(h,"leader",0);h=select("discard2-at1",h,"discard",s);require(project(h).equals(s),"reference lasso projected return (not full LTS cycle proof)");
        Set<String> e=change(s,new String[]{},"M1","P1>has>M1");h=select("create1",start,"create-msg",e);
        for(int i=1;i<4;i++){e=change(e,new String[]{"P"+i+">has>M1"},"P"+(i+1)+">has>M1");h=select("forward1-to"+(i+1),h,"forward",e);}
        e=change(e,new String[]{"P4>has>M1","M1","P4>next>P1","P1:follower"},"P1:leader");h=select("elect1",h,"leader",e);count(h,"hasLeader",1);count(h,"twoLeaders",0);count(h,"hasMsg",0);
        Set<String> d=deleted(s,1,2,3);h=select("delete2",start,"del-proc",d);d=deleted(d,1,3,4);h=select("delete3",h,"del-proc",d);
        List<HostGraph> aliases=targets("two-process-alias",h,"del-proc");
        Set<Set<String>> aliasExpected=new HashSet<Set<String>>();aliasExpected.add(deleted(d,1,4,1));aliasExpected.add(deleted(d,4,1,4));
        Set<Set<String>> aliasActual=new HashSet<Set<String>>();for(HostGraph t:aliases)aliasActual.add(project(t));
        require(aliases.isEmpty()||aliases.size()==2&&aliasActual.equals(aliasExpected),"two-process alias case classified");System.out.println("ALIAS_CLASS\t"+(aliases.isEmpty()?"REJECTED":"PRESERVED_ENDPOINT_ALIAS"));
        GTS gts=new GTS(grammar);GraphState gs=gts.startState();require(project(gs.getGraph()).equals(s),"GTS initial host agrees");
        Set<Set<String>> expectedGts=createExpected(s,1,2,3,4);for(int i=1;i<=4;i++)expectedGts.add(deleted(s,(i+2)%4+1,i,i%4+1));
        Set<Set<String>> actualGts=new HashSet<Set<String>>();int nGts=0;
        for(MatchResult m:new ArrayList<MatchResult>(gs.getMatches())){
            if(++applications>CAP)throw new IllegalStateException("application budget exceeded");
            String n=m.getAction().getQualName().toString();System.out.println("GTS_MATCH\t"+n+"\t"+m.getEvent().getAnchorMap());
            RuleTransition t=gs.applyMatch(m);require(!t.target().isError(),"GTS target not error");actualGts.add(project(t.target().getGraph()));nGts++;
        }
        require(nGts==8&&actualGts.equals(expectedGts),"native GTS initial outgoing successor coverage");
        System.out.println("G02.2_PASS\tchecks="+checks+"\tapplications="+applications+"\tGTS_initial_matches="+nGts);
    }
}
