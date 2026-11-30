import amie.data.KB;
import amie.rules.Rule;
import amie.rules.format.OutputColumn;
import java.util.List;

class GndAmieFunctionalProbe {
    public static void main(String[] args) {
        KB kb = new KB();
        for (char letter = 'a'; letter <= 'z'; letter++) {
            String variable = "?" + letter;
            int term = kb.map(variable);
            if (term != -1 - (letter - 'a')) throw new AssertionError(variable);
        }
        for (String[] vars : new String[][] {{"?a", "?b"}, {"?b", "?a"}, {"?z", "?c"}}) {
            int[] head = {kb.map(vars[0]), kb.map("s"), kb.map(vars[1])};
            Rule rule = new Rule(head, List.of(new int[]{head[0], kb.map("r"), head[2]}), 1, kb);
            for (int position : new int[]{0, 2}) {
                rule.setFunctionalVariablePosition(position);
                System.out.println(rule.getRuleString() + "\t" + position + "\t" + rule.getOutputColumn(OutputColumn.FunctionalVariable));
            }
        }
    }
}
