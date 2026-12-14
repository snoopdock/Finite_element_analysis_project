import nl.utwente.groove.io.Groove;
import nl.utwente.groove.util.QualName;
import nl.utwente.groove.match.Proof;
import nl.utwente.groove.explore.ExploreType;
import nl.utwente.groove.util.Version;
import nl.utwente.groove.grammar.*;
import nl.utwente.groove.grammar.model.*;
import nl.utwente.groove.grammar.host.*;
import nl.utwente.groove.grammar.type.*;
import nl.utwente.groove.graph.EdgeRole;
import nl.utwente.groove.algebra.AlgebraFamily;
import nl.utwente.groove.grammar.rule.*;
import nl.utwente.groove.match.TreeMatch;
import nl.utwente.groove.transform.*;
import nl.utwente.groove.lts.*;
import java.util.*;

/** G03.2a: bounded modern unchanged-grammar admission, not exhaustive verification. */
public class ModernAdmission {
    static int checks=0, applications=0;
    static Grammar grammar;
    static boolean executableOnly=false;
    static void assertFamily(HostGraph h,AlgebraFamily family,String label){
        int values=0;
        for(HostNode n:h.nodeSet())if(n instanceof ValueNode){ValueNode v=(ValueNode)n;require(v.getAlgebra()==family.getAlgebra(v.getSort()),label+" algebra "+v);values++;}
        require(values>0,label+" nonvacuous value carrier");
    }
    static void executable(HostGraph h,String label){if(executableOnly)assertFamily(h,grammar.getProperties().getAlgebraFamily(),label);}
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
    static List<String> snapshot(HostGraph h){
        List<String> raw=new ArrayList<String>();
        for(HostNode n:h.nodeSet())raw.add("node "+n.getNumber()+" "+n.getType().label().toParsableString()+(n instanceof ValueNode?" value="+((ValueNode)n).getSymbol():""));
        for(HostEdge e:h.edgeSet())raw.add("edge "+e.source().getNumber()+" "+e.label().toParsableString()+" "+e.target().getNumber());
        Collections.sort(raw);return raw;
    }
    static void dump(String label,HostGraph h){
        System.out.println("GRAPH\t"+label+"\t"+project(h));
        for(String row:snapshot(h))System.out.println("RAW\t"+label+"\t"+row);
    }
    static List<HostGraph> targets(String label,HostGraph h,String name){
        List<HostGraph> result=new ArrayList<HostGraph>();
        executable(h,label+" source");
        List<String> before=snapshot(h);
        Collection<Proof> matches=rule(name).getProver().getAllMatches(h);
        System.out.println("MATCHES\t"+label+"\t"+name+"\t"+matches.size());
        for(Proof p:matches){
            if(++applications>CAP)throw new IllegalStateException("application budget exceeded");
            RuleApplication app=new RuleApplication(new nl.utwente.groove.transform.Record(grammar,h.getFactory()).getEvent(p),h);
            HostGraph t=app.getTarget(); executable(t,label+" target");project(t);result.add(t);
            System.out.println("WITNESS\t"+label+"\t"+name+"\t"+p.getPatternMap()+"\t"+app.getMorphism()+"\t"+project(t));
            dump(label+"-"+name+"-application-"+applications,t);
            require(snapshot(h).equals(before),label+" raw source unchanged");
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
        executable(h,name+" query host");
        int n=rule(name).getProver().getAllMatches(h).size();System.out.println("OBSERVE\t"+name+"\t"+n);
        require(n==expected,name+" expected match count "+expected);
    }
    static void census(HostGraph h,String name,Set<Set<String>> expected){
        List<HostGraph> ts=targets("census",h,name);Set<Set<String>> actual=new HashSet<Set<String>>();for(HostGraph t:ts)actual.add(project(t));
        require(actual.equals(expected)&&ts.size()==expected.size(),name+" complete projected match census for selected state");
    }
    static Set<Set<String>> createExpected(Set<String> s,int... nums){Set<Set<String>> all=new HashSet<Set<String>>();for(int i:nums)all.add(change(s,new String[]{},"M"+i,"P"+i+">has>M"+i));return all;}
    static Set<String> deleted(Set<String> s,int pred,int victim,int succ){return change(s,new String[]{"P"+pred+">next>P"+victim,"P"+victim+">next>P"+succ,"P"+victim,"P"+victim+":follower"},"P"+pred+">next>P"+succ);}
    // Raw pattern diagnostics: the modern checker excludes value-target edges.
    // Compare both the actual admission predicate and direct proof census to a
    // separate structural calculation; preserve failed predictions as evidence.
    static void danglingCandidates(String label,HostGraph h,String name,Map<Integer,Set<String>> expected,boolean endpointAlias){
        executable(h,label+" dangling host");
        Rule r=rule(name);Map<Integer,Set<String>> actual=new TreeMap<>();
        List<TreeMatch> raw=r.getProver().getMatcher(h.isSimple()).findAll(h,null);
        require(r.getEraserNodes().length==1,label+" exactly one eraser node");
        RuleNode victim=r.getEraserNodes()[0];int admitted=0;
        for(TreeMatch tm:raw){
            RuleToHostMap map=tm.getPatternMap();HostNode v=map.getNode(victim);
            Set<HostEdge> remaining=new HashSet<>(h.edgeSet(v));
            for(RuleEdge edge:r.lhs().edgeSet(victim)){
                HostEdge image=map.getEdge(edge);
                if(image!=null)remaining.remove(image);
            }
            Set<String> missing=rows(), structural=rows();
            for(HostEdge edge:remaining){
                missing.add(edge.label().text());
                if(!(edge.target() instanceof ValueNode))structural.add(edge.label().text());
            }
            int nr=number(h,v,"nr");
            boolean valid=r.getProver().isValidPatternMap(h,map);
            System.out.println("DANGLING_CANDIDATE\t"+label+"\t"+nr+"\tmissing="+missing+"\tstructural="+structural+"\tvalid="+valid+"\t"+map);
            require(valid==structural.isEmpty(),label+" value-target exclusion prediction");
            require(actual.put(nr,missing)==null,label+" one raw candidate per victim");
            if(name.equals("del-proc")){
                Set<HostNode> preserved=new HashSet<>();
                for(RuleNode n:r.lhs().nodeSet())if(!n.equals(victim)&&map.getNode(n)!=null&&!(map.getNode(n) instanceof ValueNode))preserved.add(map.getNode(n));
                require(preserved.size()==(endpointAlias?1:2),label+" preserved endpoint alias classification");
            }
            if(valid)admitted++;
        }
        System.out.println("DANGLING_PROBE\t"+label+"\t"+name+"\traw="+raw.size()+"\tadmitted="+admitted);
        require(raw.size()==expected.size()&&actual.equals(expected),label+" exact raw candidate and obstruction census");
        count(h,name,admitted);
    }
    static Map<Integer,Set<String>> blocked(int... nums){
        Map<Integer,Set<String>> m=new TreeMap<Integer,Set<String>>();for(int n:nums)m.put(n,rows("nr"));return m;
    }
    static HostNode proc(HostGraph h,int nr){
        for(HostNode n:h.nodeSet())if(!(n instanceof ValueNode)&&n.getType().label().text().equals("Proc")&&number(h,n,"nr")==nr)return n;
        throw new IllegalStateException("missing process "+nr);
    }
    // Explicitly synthetic host, never presented as a reachable state of the original grammar.
    static HostGraph fixture(HostGraph source,String name,Set<HostNode> omitted,int from,int to){
        HostGraph result=source.newGraph(name);
        for(HostNode n:source.nodeSet())if(!omitted.contains(n))((nl.utwente.groove.graph.GGraph<HostNode,HostEdge>)result).addNode(n);
        for(HostEdge edge:source.edgeSet())if(!omitted.contains(edge.source())&&!omitted.contains(edge.target()))((nl.utwente.groove.graph.GGraph<HostNode,HostEdge>)result).addEdge(edge);
        result.addEdge(proc(source,from),"next",proc(source,to));result.setFixed();return result;
    }
    public static void main(String[] args)throws Exception{
        System.out.println("VERSION\t"+Version.getCurrentGrooveVersion()+"\t"+System.getProperty("java.version"));
        require(Version.getCurrentGrooveVersion().equals("8.0.0"),"native modern version");
        require(System.getProperty("java.specification.version").equals("21"),"Java 21");
        GrammarModel model=Groove.loadGrammar(args[0]);System.out.println("PARSE_ERRORS\t"+model.getErrors());
        require(!model.hasErrors(),"grammar parse");grammar=model.toGrammar();
        System.out.println("ACTIVE_HOST\t"+model.getActiveNames(ResourceKind.HOST));System.out.println("ACTIVE_TYPE\t"+model.getActiveNames(ResourceKind.TYPE));
        require(model.getActiveNames(ResourceKind.HOST).equals(Collections.singleton(QualName.name("start-4"))),"selected start-4");
        require(model.getActiveNames(ResourceKind.TYPE).equals(Collections.singleton(QualName.name("type"))),"selected type graph");
        GrammarProperties props=grammar.getProperties();
        System.out.println("PROPERTIES\t"+props+"\tinjective="+props.isInjective()+"\tdangling="+props.isCheckDangling()+"\talgebra="+props.getAlgebraFamily()+"\tiso="+props.isCheckIsomorphism()+"\tcontrol="+model.getActiveNames(ResourceKind.CONTROL));
        require(props.isCheckDangling(),"effective dangling check");
        Set<String> active=rows(),all=rows();for(QualName n:model.getNames(ResourceKind.RULE)){RuleModel rm=model.getRuleModel(n);all.add(n.toString());System.out.println("RULE_MODEL\t"+n+"\t"+model.getActiveNames(ResourceKind.RULE).contains(n)+"\t"+rm.getRole()+"\tinjective="+rm.isInjective());}
        require(all.equals(rows("add-proc","create-msg","del-proc","discard","discard2","first-proc","forward","hasLeader","hasMsg","leader","twoLeaders")),"all eleven rule resources");
        for(Rule r:grammar.getAllRules()){active.add(r.getQualName().toString());System.out.println("RULE\t"+r.getQualName()+"\t"+r.getRole()+"\t"+r.getCondition().isInjective()+"\t"+r.getPriority());}
        require(active.equals(rows("create-msg","del-proc","discard","discard2","first-proc","forward","hasLeader","hasMsg","leader","twoLeaders")),"active rules exclude add-proc");
        for(String n:new String[]{"hasLeader","hasMsg","twoLeaders"})require(rule(n).isProperty(),n+" is property");
        for(String n:new String[]{"create-msg","del-proc","discard","discard2","first-proc","forward","leader"})require(!rule(n).isProperty(),n+" is transformer");
        TypeGraph type=grammar.getTypeGraph();for(TypeNode n:type.nodeSet())System.out.println("TYPE_NODE\t"+n.label().toParsableString());
        for(TypeEdge e:type.edgeSet())System.out.println("TYPE_EDGE\t"+e.source().label().toParsableString()+"\t"+e.label().toParsableString()+"\t"+e.target().label().toParsableString());
        require(!type.isImplicit()&&type.getNode("type:Proc")!=null&&type.getNode("type:Msg")!=null&&type.getNode("type:Counter")!=null,"explicit type carrier");
        HostGraph resource=grammar.getStartGraph();
        require(props.getAlgebraFamily()==AlgebraFamily.DEFAULT,"effective Java algebra");
        System.out.println("RESOURCE_ALGEBRA\t"+resource.nodeSet().stream().filter(n->n instanceof ValueNode).map(n->((ValueNode)n).getAlgebra().getName()).distinct().toList());
        require(props.getSemantics()==Semantics.SPO_SIMPLE,"effective legacy SPO-simple semantics");
        require(props.isUseStoredNodeIds(),"legacy stored node IDs");
        require(!props.isInjective(),"effective noninjective matching");
        require(props.isCheckIsomorphism(),"effective isomorphism checking");
        System.out.println("EFFECTIVE\tgrammarVersion="+props.getGrammarVersion()+"\tsemantics="+props.getSemantics()+"\tstoredIDs="+props.isUseStoredNodeIds()+"\tmatchBound="+props.getMatchBound()+"\tregexp="+props.getRegExpMatching()+"\texploration="+ExploreType.ofGrammar(model));
        var resourceBefore=snapshot(resource);
        GTS gts=new GTS(grammar);GraphState gs=gts.startState();
        HostGraph start=gs.getGraph();
        executableOnly=true;executable(start,"execution-start");dump("start",start);
        require(start.isSimple(),"actual host simple graph");
        require(project(resource).equals(project(start)),"resource and actual GTS initial projection");
        require(snapshot(resource).equals(resourceBefore),"resource unchanged by initial execution preparation");
        Set<String> s=rows("C","C:count=4","P1","P2","P3","P4","P1:follower","P2:follower","P3:follower","P4:follower","P1>next>P2","P2>next>P3","P3>next>P4","P4>next>P1");
        require(project(start).equals(s),"exact initial projected ring");
        for(String n:new String[]{"first-proc","forward","discard","discard2","leader","hasLeader","hasMsg","twoLeaders"})count(start,n,0);
        census(start,"create-msg",createExpected(s,1,2,3,4));
        danglingCandidates("initial-delete",start,"del-proc",blocked(1,2,3,4),false);
        Set<String> s2=change(s,new String[]{},"M2","P2>has>M2");HostGraph h=select("create2",start,"create-msg",s2);count(h,"hasMsg",1);
        // Use the actual GTS algebra carrier, not the historical symbolic-resource path.
        System.out.println("ALGEBRA_BOUNDARY\tconfigured GTS host and all direct targets checked");
        executable(h,"normalised-held");
        census(h,"create-msg",createExpected(s2,1,3,4));Map<Integer,Set<String>> held=blocked(1,2,3,4);held.put(2,rows("nr","has"));danglingCandidates("delete-with-message",h,"del-proc",held,false);
        Set<String> s3=change(s2,new String[]{"P2>has>M2"},"P3>has>M2");h=select("forward2-to3",h,"forward",s3);census(h,"create-msg",createExpected(s3,1,3,4));
        Set<String> s4=change(s3,new String[]{"P3>has>M2"},"P4>has>M2");h=select("forward2-to4",h,"forward",s4);
        count(h,"forward",0);count(h,"leader",0);h=select("discard2-at1",h,"discard",s);require(project(h).equals(s),"reference lasso projected return (not full LTS cycle proof)");
        Set<String> e=change(s,new String[]{},"M1","P1>has>M1");h=select("create1",start,"create-msg",e);
        for(int i=1;i<4;i++){e=change(e,new String[]{"P"+i+">has>M1"},"P"+(i+1)+">has>M1");h=select("forward1-to"+(i+1),h,"forward",e);}
        e=change(e,new String[]{"P4>has>M1","M1","P4>next>P1","P1:follower"},"P1:leader");h=select("elect1",h,"leader",e);count(h,"hasLeader",1);count(h,"twoLeaders",0);count(h,"hasMsg",0);
        // Synthetic two-process ring; no reachability claim is made by constructing this fixture.
        Set<HostNode> omitted=new HashSet<HostNode>(Arrays.asList(proc(start,2),proc(start,3)));
        HostGraph pair=fixture(start,"synthetic-two-process",omitted,1,4);
        Set<String> d=deleted(deleted(s,1,2,3),1,3,4);require(project(pair).equals(d),"synthetic two-process ring structure");dump("synthetic-two-process",pair);
        danglingCandidates("synthetic-alias",pair,"del-proc",blocked(1,4),true);
        System.out.println("ALIAS_CLASS\tRAW_ENDPOINT_ALIAS_TESTED");
        // A separate synthetic incoming edge to a leader exposes discard2's unmatched nr edge.
        HostGraph withMessage=select("create4-after-election",h,"create-msg",change(e,new String[]{},"M4","P4>has>M4"));
        HostGraph discardFixture=fixture(withMessage,"synthetic-discard2",Collections.<HostNode>emptySet(),4,1);
        require(project(discardFixture).equals(change(project(withMessage),new String[]{},"P4>next>P1")),"synthetic discard2 structure");
        dump("synthetic-discard2",discardFixture);danglingCandidates("synthetic-discard2",discardFixture,"discard2",blocked(4),false);
        require(project(start).equals(s)&&project(h).equals(e),"original source graphs unchanged by synthetic diagnostics");
        executable(gs.getGraph(),"GTS start");require(project(gs.getGraph()).equals(s),"GTS initial host agrees");
        // Exact modern source-derived deletion outcomes, not a forced historical count.
        Set<Set<String>> deleteInitial=new HashSet<>();
        for(int i=1;i<=4;i++)deleteInitial.add(deleted(s,i==1?4:i-1,i,i==4?1:i+1));
        census(start,"del-proc",deleteInitial);
        Set<Set<String>> deleteHeld=new HashSet<>();
        for(int i:new int[]{1,3,4})deleteHeld.add(deleted(s2,i==1?4:i-1,i,i==4?1:i+1));
        HostGraph heldGraph=select("held2-replay",start,"create-msg",s2);
        census(heldGraph,"del-proc",deleteHeld);
        census(pair,"del-proc",new HashSet<>(List.of(deleted(d,4,1,4),deleted(d,1,4,1))));
        census(discardFixture,"discard2",Set.of(change(project(discardFixture),new String[]{"P4>has>M4","M4"})));
        Map<String,Set<Set<String>>> expectedGts=new TreeMap<>();
        expectedGts.put("create-msg",createExpected(s,1,2,3,4));expectedGts.put("del-proc",deleteInitial);
        Map<String,Set<Set<String>>> actualGts=new TreeMap<>();int nGts=0;
        for(MatchResult m:new ArrayList<>(gs.getMatches())){
            if(++applications>CAP)throw new IllegalStateException("application budget exceeded");
            String n=m.getAction().getQualName().toString();
            System.out.println("GTS_MATCH\t"+n+"\t"+m.getEvent().getAnchorMap());
            RuleTransition t=gs.applyMatch(m);require(!t.target().isError(),"GTS target not error");
            executable(t.target().getGraph(),"GTS target");
            dump("GTS-"+n+"-"+nGts,t.target().getGraph());
            require(actualGts.computeIfAbsent(n,k->new HashSet<>()).add(project(t.target().getGraph())),"distinct projected successor per rule");
            nGts++;
        }
        System.out.println("GTS_CENSUS\t"+actualGts);
        require(nGts==8&&actualGts.equals(expectedGts),"native GTS initial outgoing successor coverage (modern prediction)");
        System.out.println("G03.2a_PASS\tchecks="+checks+"\tapplications="+applications+"\tGTS_initial_matches="+nGts);
    }
}
