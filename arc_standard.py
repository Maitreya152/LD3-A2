import sys

SH = 0; RA = 1; LA = 2;

labels = ["nsubj", "csubj", "nsubjpass", "csubjpass", "dobj", "iobj", "ccomp", "xcomp", "nmod", "advcl", "advmod", "neg", "aux", "auxpass", "cop", "mark", "discourse", "vocative", "expl", "nummod", "acl", "amod", "appos", "det", "case", "compound", "mwe", "goeswith", "name", "foreign", "conj", "cc", "punct", "list", "parataxis", "remnant", "dislocated", "reparandum", "root", "dep", "nmod:npmod", "nmod:tmod", "nmod:poss", "acl:relcl", "cc:preconj", "compound:prt"]

def read_sentences():
    sentence = []
    sentences = []
    for line in sys.stdin:
        line = line.strip()
        if not line:
            if sentence:
                sentences.append(sentence)
                sentence = []
        elif line[0] != "#":
            token = line.split("\t")
            sentence.append(token)
    if sentence:
        sentences.append(sentence)
    return(sentences)

def attach_orphans(arcs, n):
    attached = [d for (h, d, l) in arcs]
    for i in range(1, n):
        if i not in attached:
            arcs.append((0, i, "root"))

def print_tab(arcs, words, tags):
    hs = {}; ls = {}
    for (h, d, l) in arcs:
        hs[d] = h; ls[d] = l
    for i in range(1, len(words)):
        print("\t".join([words[i], tags[i], str(hs.get(i, 0)), ls.get(i, "root")]))
    print()

def transition(trans, stack, buffer, arcs):
    if trans[0] == SH:
        stack.insert(0, buffer.pop(0))
    elif trans[0] == LA:
        # LA: stack[0] is head of stack[1]
        label = trans[1]
        arcs.append((stack[0], stack[1], label))
        stack.pop(1)
    elif trans[0] == RA:
        # RA: stack[1] is head of stack[0]
        label = trans[1]
        arcs.append((stack[1], stack[0], label))
        stack.pop(0)
    return stack, buffer, arcs

def oracle(stack, buffer, heads, gold_labels, arcs):
    if len(stack) < 2:
        return (SH, "_")
    
    s0 = stack[0]
    s1 = stack[1]
    
    # LA: s0 is head of s1
    if heads[s1] == s0:
        # check if s1 has all its dependents already
        all_dependents_attached = True
        for i in range(len(heads)):
            if heads[i] == s1:
                if not any(d == i for (h, d, l) in arcs):
                    all_dependents_attached = False
                    break
        if all_dependents_attached:
            return (LA, gold_labels[s1])
        
    # RA: s1 is head of s0
    if heads[s0] == s1:
        # check if s0 has all its dependents already
        all_dependents_attached = True
        for i in range(len(heads)):
            if heads[i] == s0:
                if not any(d == i for (h, d, l) in arcs):
                    all_dependents_attached = False
                    break
        if all_dependents_attached:
            return (RA, gold_labels[s0])
            
    if buffer:
        return (SH, "_")
    else:
        # This case should rarely happen in gold oracle if projective
        return (RA, "root") # Fallback to avoid infinite loop

def parse(sentence):
    sentence.insert(0, ("root", "_", "0", "_"))
    words = [sentence[i][0] for i in range(len(sentence))]
    tags = [sentence[i][1] for i in range(len(sentence))]
    heads = [int(sentence[i][2]) for i in range(len(sentence))]
    gold_labels = [sentence[i][3] for i in range(len(sentence))]
    stack = [0]
    buffer = [x for x in range(1, len(words))]
    arcs = []
    
    while buffer or len(stack) > 1:
        trans = oracle(stack, buffer, heads, gold_labels, arcs)
        stack, buffer, arcs = transition(trans, stack, buffer, arcs)
        if not buffer and len(stack) == 1:
            break
            
    attach_orphans(arcs, len(words))
    print_tab(arcs, words, tags)

if __name__ == "__main__":
    for sentence in read_sentences():
        parse(sentence)
