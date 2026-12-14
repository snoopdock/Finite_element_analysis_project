import groove.util.Groove;
import groove.grammar.*;
import groove.grammar.model.*;
import groove.grammar.host.*;
import groove.grammar.rule.*;
import groove.match.TreeMatch;
import groove.transform.*;
import groove.lts.*;
import java.util.*;

/** C03: bounded observation, not a uniqueness or reachability qualification. */
public class HistoricalNacDiagnostic extends HistoricalAdmission {
    static List<String> snapshot(HostGraph h) {
        List<String> result=new ArrayList<String>();
        for(HostNode n:h.nodeSet())result.add("node "+n.getNumber()+" "+n.getType().label().toParsableString()+(n instanceof ValueNode?" value="+((ValueNode)n).getSymbol():""));
        for(HostEdge e:h.edgeSet())result.add("edge "+e.source().getNumber()+" "+e.label().toParsableString()+" "+e.target().getNumber());
        Collections.sort(result);return result;
    }
    static void raw(String label,HostGraph h) {
        for(String row:snapshot(h))System.out.println("NAC_RAW\t"+label+"\t"+row);
    }
    static Map<String,Integer> messages(HostGraph h) {
        require(h.checkTypeConstraints().isEmpty(),"C03 type constraints");
        Map<String,Integer> result=new TreeMap<String,Integer>();
        for(HostNode n:h.nodeSet())if(!(n instanceof ValueNode)&&n.getType().label().text().equals("Msg")) {
            List<HostNode> owners=new ArrayList<HostNode>();
            for(HostEdge e:h.edgeSet(n))if(e.target().equals(n)&&e.label().text().equals("has")&&e.source().getType().label().text().equals("Proc"))owners.add(e.source());
            require(owners.size()==1,"C03 exactly one owner for message node "+n.getNumber());
            String key="P"+number(h,owners.get(0),"nr")+":M"+number(h,n,"nr");
            result.put(key,result.containsKey(key)?result.get(key)+1:1);
        }
        return result;
    }
    static String added(Map<String,Integer> before,Map<String,Integer> after) {
        Map<String,Integer> delta=new TreeMap<String,Integer>(after);
        for(Map.Entry<String,Integer> e:before.entrySet())delta.put(e.getKey(),(delta.containsKey(e.getKey())?delta.get(e.getKey()):0)-e.getValue());
        String key=null;
        for(Map.Entry<String,Integer> e:delta.entrySet())if(e.getValue()!=0){require(e.getValue()==1&&key==null,"C03 single-message creation delta");key=e.getKey();}
        require(key!=null,"C03 nonempty creation delta");return key;
    }
    static void condition(String path,Condition c,int depth) {
        require(depth<=16,"C03 condition depth bound");
        System.out.println("NAC_CONDITION\t"+path+"\t"+c.getOp()+"\t"+c.getName()+"\troot="+c.getRoot()+"\tpattern="+c.getPattern());
        if(c.hasPattern()){
            for(RuleNode n:c.getPattern().nodeSet())System.out.println("NAC_PATTERN_NODE\t"+path+"\t"+n+"\t"+n.getClass().getName());
            for(RuleEdge e:c.getPattern().edgeSet())System.out.println("NAC_PATTERN_EDGE\t"+path+"\t"+e);
        }
        int i=0;for(Condition sub:c.getSubConditions())condition(path+"."+(i++),sub,depth+1);
    }
    static void tree(String path,TreeMatch m,int depth) {
        require(depth<=16,"C03 match tree depth bound");
        System.out.println("NAC_TREE\t"+path+"\t"+m.getOp()+"\t"+m.getCondition().getName()+"\t"+m.getPatternMap());
        int i=0;for(TreeMatch sub:m.getSubMatches())tree(path+"."+(i++),sub,depth+1);
    }
    static Set<String> direct(String label,HostGraph h) {
        List<String> source=snapshot(h);Map<String,Integer> before=messages(h);raw(label+"-source",h);
        Rule r=rule("create-msg");List<TreeMatch> rawMatches=r.getMatcher(h.isSimple()).findAll(h,null);
        require(rawMatches.size()<=16,"C03 raw match cap");int index=0;
        for(TreeMatch m:rawMatches)tree(label+"."+(index++),m,0);
        Collection<Proof> proofs=r.getAllMatches(h,null);require(proofs.size()<=16,"C03 proof cap");
        Set<String> outcomes=new TreeSet<String>();index=0;
        for(Proof p:proofs){
            if(++applications>CAP)throw new IllegalStateException("application budget exceeded");
            RuleApplication app=new RuleApplication(p.newEvent(new groove.transform.Record(grammar,h.getFactory())),h);
            HostGraph t=app.getTarget();String id=label+"-target-"+(index++);raw(id,t);
            Map<String,Integer> after=messages(t);String delta=added(before,after);
            System.out.println("NAC_DIRECT\t"+label+"\t"+delta+"\t"+after+"\t"+p.getPatternMap()+"\t"+app.getMorphism());
            outcomes.add(delta);
        }
        require(snapshot(h).equals(source),"C03 direct source raw graph unchanged");
        System.out.println("NAC_CENSUS\t"+label+"\traw="+rawMatches.size()+"\tproofs="+proofs.size()+"\tdeltas="+outcomes);
        return outcomes;
    }
    static Set<String> gtsCensus(String label,GraphState gs)throws Exception {
        HostGraph h=gs.getGraph();List<String> source=snapshot(h);raw(label+"-source",h);Map<String,Integer> before=messages(h);
        Set<String> outcomes=new TreeSet<String>();int index=0;
        List<MatchResult> matches=new ArrayList<MatchResult>(gs.getMatches());require(matches.size()<=32,"C03 GTS match cap");
        for(MatchResult m:matches){
            String action=m.getAction().getQualName().toString();System.out.println("NAC_GTS_MATCH\t"+label+"\t"+action+"\t"+m.getEvent().getAnchorMap());
            if(!action.equals("create-msg"))continue;
            if(++applications>CAP)throw new IllegalStateException("application budget exceeded");
            RuleTransition t=gs.applyMatch(m);require(!t.target().isError(),"C03 GTS target not error");
            raw(label+"-target-"+(index++),t.target().getGraph());Map<String,Integer> after=messages(t.target().getGraph());
            String delta=added(before,after);outcomes.add(delta);
            System.out.println("NAC_GTS\t"+label+"\t"+delta+"\t"+after);
        }
        require(snapshot(h).equals(source),"C03 GTS source raw graph unchanged");
        System.out.println("NAC_GTS_CENSUS\t"+label+"\tapplications="+index+"\tdeltas="+outcomes);return outcomes;
    }
    static void investigate(String path,HostGraph held,Set<String> initial,Set<String> heldRows)throws Exception {
        Grammar original=grammar;
        condition("create-msg",rule("create-msg").getCondition(),0);
        System.out.println("NAC_RHS\t"+rule("create-msg").rhs());
        Set<String> reused=direct("reused-direct",held);
        try {
            grammar=Groove.loadGrammar(path).toGrammar();
            HostGraph fresh=select("fresh-create2",grammar.getStartGraph(),"create-msg",heldRows);
            Set<String> isolated=direct("fresh-direct",fresh);
            grammar=Groove.loadGrammar(path).toGrammar();
            GTS gts=new GTS(grammar);GraphState gs=gts.startState(),selected=null;
            require(project(gs.getGraph()).equals(initial),"C03 fresh GTS start");
            List<MatchResult> matches=new ArrayList<MatchResult>(gs.getMatches());require(matches.size()<=32,"C03 initial GTS match cap");int found=0;
            for(MatchResult m:matches)if(m.getAction().getQualName().toString().equals("create-msg")){
                if(++applications>CAP)throw new IllegalStateException("application budget exceeded");
                RuleTransition t=gs.applyMatch(m);require(!t.target().isError(),"C03 initial target not error");
                if(project(t.target().getGraph()).equals(heldRows)){selected=t.target();found++;}
            }
            require(found==1,"C03 GTS uniquely selects create2 successor");
            Set<String> onGts=direct("direct-on-gts-host",selected.getGraph());
            Set<String> viaGts=gtsCensus("fresh-gts",selected);
            System.out.println("NAC_PATH_COMPARISON\t"+reused+"\t"+isolated+"\t"+onGts+"\t"+viaGts);
            require(reused.equals(rows("P1:M1","P2:M2","P3:M3","P4:M4"))&&isolated.equals(reused),"C04 symbolic negative control reproduces duplicate");
            require(onGts.equals(rows("P1:M1","P3:M3","P4:M4"))&&viaGts.equals(onGts),"C04 concrete GTS control excludes duplicate");
            System.out.println("NAC_C03_DIAGNOSTIC_COMPLETE");
        } finally {grammar=original;}
    }
}
