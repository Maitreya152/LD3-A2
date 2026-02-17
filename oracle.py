import sys

SH = 0; RE = 1; RA = 2; LA = 3;

labels = ["nsubj", "csubj", "nsubjpass", "csubjpass", "dobj", "iobj", "ccomp", "xcomp", "nmod", "advcl", "advmod", "neg", "aux", "auxpass", "cop", "mark", "discourse", "vocative", "expl", "nummod", "acl", "amod", "appos", "det", "case", "compound", "mwe", "goeswith", "name", "foreign", "conj", "cc", "punct", "list", "parataxis", "remnant", "dislocated", "reparandum", "root", "dep", "nmod:npmod", "nmod:tmod", "nmod:poss", "acl:relcl", "cc:preconj", "compound:prt"]

def read_sentences():
    sentence = []
    sentences = []
    for line in sys.stdin:
        line = line.strip()
        if not line:
            sentences.append(sentence)
            sentence = []
        elif line[0] != "#":
            token = line.split("\t")
            sentence.append(token)
    return(sentences)

def attach_orphans(arcs, n):
    attached = []
    for (h, d, l) in arcs:
        attached.append(d)
    for i in range(1, n):
        if not i in attached:
            arcs.append((0, i, "root"))

def print_tab(arcs, words, tags):
    hs = {}
    ls = {}
    for (h, d, l) in arcs:
        hs[d] = h
        ls[d] = l
    for i in range(1, len(words)):
        print("\t".join([words[i], tags[i], str(hs[i]), ls[i]]))
    print()
        
def print_tree(root, arcs, words, indent):
    if root == 0:
        print(" ".join(words[1:]))
    children = [(root, i, l) for i in range(len(words)) for l in labels if (root, i, l) in arcs]
    for (h, d, l) in sorted(children):
        print(indent + l + "(" + words[h] + "_" + str(h) + ", " + words[d] + "_" + str(d) + ")")
        print_tree(d, arcs, words, indent + "  ")

def transition(trans, stack, buffer, arcs):
    if trans[0] == SH:
        stack.insert(0, buffer.pop(0))
    elif trans[0] == RE:
        stack.pop(0)
    elif trans[0] == RA:
        label = trans[1]
        arcs.append((stack[0], buffer[0], label))
        stack.insert(0, buffer.pop(0))
    elif trans[0] == LA:
        label = trans[1]
        arcs.append((buffer[0], stack[0], label))
        stack.pop(0)
    return stack, buffer, arcs

def oracle(stack, buffer, heads, labels, arcs):
    if not stack:
        return (SH, "_")
    
    top = stack[0]
    nxt = buffer[0]
    
    # LA: nxt is head of top
    if heads[top] == nxt:
        return (LA, labels[top])
    
    # RA: top is head of nxt
    if heads[nxt] == top:
        return (RA, labels[nxt])
        
    # RE: top has a head and all its dependents are already attached
    # Check if top has a head
    has_head = False
    for (h, d, l) in arcs:
        if d == top:
            has_head = True
            break
            
    if has_head:
        # Check if all gold dependents of top are already in arcs
        # Dependents of top are any i such that heads[i] == top
        all_dependents_attached = True
        for i in range(len(heads)):
            if heads[i] == top:
                # Check if i has a head in arcs
                i_has_head = False
                for (h_a, d_a, l_a) in arcs:
                    if d_a == i:
                        i_has_head = True
                        break
                if not i_has_head:
                    all_dependents_attached = False
                    break
        if all_dependents_attached:
            return (RE, "_")

    return (SH, "_")

def parse(sentence):
    sentence.insert(0, ("root", "_", "0", "_"))
    words = [sentence[i][0] for i in range(len(sentence))]
    tags = [sentence[i][1] for i in range(len(sentence))]
    heads = [int(sentence[i][2]) for i in range(len(sentence))]
    labels = [sentence[i][3] for i in range(len(sentence))]
    stack = [0]
    buffer = [x for x in range(1, len(words))]
    arcs = []
    while buffer:
        trans = oracle(stack, buffer, heads, labels, arcs)
        # print(f"Stack: {stack}, Buffer: {buffer}, Transition: {trans}")
        stack, buffer, arcs = transition(trans, stack, buffer, arcs)
    attach_orphans(arcs, len(words))
    if tab_format:
        print_tab(arcs, words, tags)
    else:
        print_tree(0, arcs, words, "")

if __name__ == "__main__":
    tab_format = False
    if len(sys.argv) == 2 and sys.argv[1] == "tab":
        tab_format = True
    for sentence in read_sentences():
        parse(sentence)
