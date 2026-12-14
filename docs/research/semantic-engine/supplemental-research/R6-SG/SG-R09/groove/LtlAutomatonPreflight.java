import groove.verify.*;
import gov.nasa.ltl.graph.Literal;
import groove.grammar.QualName;
import java.util.*;
/** Native translation/guard probe only: no GTS or LTLStrategy execution. */
public class LtlAutomatonPreflight {
    public static void main(String[] args)throws Exception {
        HistoricalCtl.need(groove.util.Version.getCurrentGrooveVersion().equals("5.7.0"),"binary version");
        for(String bad:new String[]{"G (","AG hasLeader"}){boolean rejected=false;try{Formula.parse(bad).toLtlFormula();}catch(groove.util.parse.FormatException e){rejected=true;}HistoricalCtl.need(rejected,"invalid LTL accepted");HistoricalCtl.line("PF_REJECT",HistoricalCtl.enc(bad));}
        for(int i=0;i<HistoricalLtl.LTL.length;i++){
            String formula=HistoricalLtl.LTL[i];
            BuchiGraph bg=BuchiGraph.getPrototype().newBuchiGraph(gov.nasa.ltl.trans.Formula.Not(Formula.parse(formula).toLtlFormula()));
            List<BuchiLocation> nodes=new ArrayList<>();nodes.add(bg.getInitial());Set<BuchiLocation> seen=Collections.newSetFromMap(new IdentityHashMap<BuchiLocation,Boolean>());seen.add(bg.getInitial());int edges=0,guards=0;
            for(int j=0;j<nodes.size();j++){HistoricalCtl.line("PF_B",i+1,nodes.get(j).getNumber(),nodes.get(j).isAccepting());for(BuchiTransition t:nodes.get(j).outTransitions()){
                if(seen.add(t.target()))nodes.add(t.target());int edge=edges++;HistoricalCtl.line("PF_A",i+1,edge,t.source().getNumber(),t.target().getNumber(),HistoricalCtl.enc(t.label().text()));for(Literal<Proposition> l:t.label().guard())HistoricalCtl.line("PF_L",i+1,edge,l.getAtom().getId(),l.isNegated());
                for(int mask=0;mask<8;mask++){
                    Set<Proposition> props=new HashSet<>();Set<String> names=new HashSet<>();for(int bit=0;bit<3;bit++)if((mask&(1<<bit))!=0){String name=HistoricalCtl.ATOMS[bit];names.add(name);props.add(Proposition.prop(QualName.name(name),Collections.<Proposition.Arg>emptyList()));}
                    boolean expected=true;for(Literal<Proposition> l:t.label().guard()){HistoricalCtl.need(l.getAtom().getId()!=null&&Arrays.asList(HistoricalCtl.ATOMS).contains(l.getAtom().getId().toString()),"guard atom");expected &= names.contains(l.getAtom().getId().toString())!=l.isNegated();}
                    HistoricalCtl.need(t.isEnabled(props)==expected,"guard mismatch");HistoricalCtl.line("PF_G",i+1,mask,edge,t.isEnabled(props));guards++;
                }
            }}
            HistoricalCtl.line("PF_START",i+1,bg.getInitial().getNumber());
            HistoricalCtl.line("AUTOMATON_PREFLIGHT",i+1,HistoricalCtl.enc(formula),nodes.size(),edges,guards);
        }
        HistoricalCtl.line("PREFLIGHT_COMPLETE","TRANSLATION_AND_GUARDS_ONLY");
    }
}
