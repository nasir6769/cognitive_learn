"""Question-level analysis: test evidence, reviewed guidance and consented history.
A test pass rate is not a cognitive/psychological score. We never infer code complexity."""
from collections import Counter
from statistics import median
GUIDE={
 "two-sum":("Distinct indices and pair sums","Try two indices i and j with j > i; check a[i]+a[j]==k. If no valid pair exists, return {-1,-1}."),
 "pair-difference":("Distinct indices and ordered differences","Check j>i and a[j]-a[i]==k, not the absolute difference. Return {-1,-1} if no valid pair exists."),
 "pair-budget":("Transfer: distinct item positions","Two items may have equal prices but must occupy different positions; compare their total to the budget."),
 "pair-discount":("Transfer: ordered differences","Choose two different positions in order; test the later price minus the earlier one."),
 "pair-delayed":("Delayed transfer: pair sums","Scan distinct pairs and compare their sum to the target; check the no-pair case."),
 "pair-delayed-2":("Delayed transfer: ordered differences","Scan distinct ordered pairs and compare the signed difference to the target."),
 "array-sum":("Accumulator","Start the sum at zero; add every element exactly once, including negative values."),
 "array-max":("Maximum invariant","Handle the empty array separately; initialize the maximum from the first value so negative inputs work."),
 "array-min":("Minimum invariant","Handle the empty array separately; initialize from the first value, then compare each remaining value."),
 "array-count":("Conditional counting","Start count at zero; increment only for a value equal to k."),
 "array-search":("Linear search and first occurrence","Check indices from zero in order; return the first match, or -1 after the loop if absent."),
 "array-sorted":("Adjacent order","Compare every neighboring pair; equal neighbors are permitted. Empty and single-element arrays are sorted."),
 "str-length":("String length","Return the number of characters, not the last index. Empty string length is zero."),
 "str-vowels":("Character membership","Count only lowercase a, e, i, o, u; check each character once."),
 "str-palindrome":("Two pointers","Compare mirrored positions from the ends; empty and one-character strings are palindromes."),
 "str-digits":("ASCII character range","Use character comparisons '0' <= c and c <= '9', not numeric integer comparisons."),
 "str-upper":("ASCII uppercase range","Count characters from 'A' through 'Z'; do not count lowercase letters."),
 "str-runs":("Adjacent runs","An empty string has zero runs; otherwise start at one and count changes between neighbors."),
 "str-a":("Character matching","Increment only when the current character is lowercase 'a'."),
 "str-change":("Adjacent changes","Start comparison at index 1; compare each character with the one before it."),
 "list-length":("Linked-list traversal","Count each node and move head=head->next until nullptr."),
 "list-sum":("Linked-list accumulator","Add head->val and advance to head->next on each iteration."),
 "list-find":("Linked-list search","Return 1 if a node value equals k; return 0 only after reaching the end."),
 "list-count":("Linked-list conditional counting","Increment only on matching nodes and advance the pointer each time."),
 "list-last":("Tail traversal","Check for an empty list first; move until head->next is null."),
 "list-middle":("Slow and fast pointers","Move slow one step and fast two while fast and fast->next exist; even length uses the second middle."),
 "list-even":("Linked-list value condition","Check val%2==0 on every node, including negative even values."),
 "list-sorted":("Adjacent node comparison","Compare each node with its next node only when both exist; duplicates are allowed."),
 "stack-brackets":("Stack matching","Push opening parentheses, pop for a closing parenthesis; never pop an empty stack, and require it empty at the end."),
 "stack-depth":("Maximum stack depth","After each push track the largest stack size; pop on closing parentheses."),
 "stack-top":("Last-in, first-out","Push values in order; check empty before reading top."),
 "stack-pop":("Safe pop","Push all values, pop once only if nonempty, then check for empty before returning top."),
 "stack-size":("Bounded repeated pops","Stop popping when k reaches zero or the stack becomes empty."),
 "stack-bottom":("Stack order","Pop until one item remains; return 0 if no items."),
 "stack-sum":("Stack traversal","While nonempty, read top, add its value, and pop exactly once."),
 "stack-cancel":("Adjacent cancellation","If the current value equals the top, pop; otherwise push. Guard against empty stack."),
 "tree-root":("Root and null checks","Check whether root exists before accessing root->val."),
 "tree-size":("Tree traversal","Visit each node once using a stack and push only non-null children."),
 "tree-sum":("Tree accumulator","Visit each node once and accumulate its value; an empty tree totals zero."),
 "tree-leaves":("Leaf condition","A leaf has neither a left nor a right child; do not count one-child nodes."),
 "tree-find":("Tree search","Visit nodes until a value equals k; do not assume a binary search tree."),
 "tree-max":("Tree maximum","Initialize from root when non-null and compare every node, including negative values."),
 "tree-left":("Leftmost path","Start at root, follow left pointers until no left child exists."),
 "tree-right":("Rightmost path","Start at root, follow right pointers until no right child exists."),
}
GUIDE.update({
 "array-subarray-sum":("Prefix sums and frequency map","Keep a running sum. Count earlier prefix sums equal to sum-k before recording the current sum."),
 "array-longest-distinct":("Sliding window and last-seen indices","Move the left boundary past the previous occurrence while scanning right; never move it backward."),
 "str-longest-distinct":("Sliding window","Track last seen character positions and maintain the longest repeated-character-free window."),
 "str-longest-k":("Sliding window with a frequency map","Expand right; shrink left until at most k character keys remain in the frequency map."),
 "list-kth-end":("Two pointers with a fixed gap","Advance fast k nodes, then move fast and slow together to locate kth from end."),
 "list-palindrome":("Mirrored comparison","Compare list values from both ends; for an extra space challenge reverse the second half and restore it."),
 "stack-next-greater":("Monotonic stack","Pop smaller values when a greater one arrives; each value is pushed and popped at most once."),
 "stack-longest-valid":("Stack of indices","Keep the index of the last unmatched close as a base; compute lengths from the top after matching."),
 "tree-height":("Level-order traversal","Use a queue, count the number of nodes at each level, then increment the height."),
 "tree-max-level":("Level-order aggregation","Sum the values of each level separately and track the maximum, including all-negative trees.")
})

def guide(task):
    return GUIDE[task.id]

def outcome_analysis(task,r):
    concept,tip=guide(task)
    total=int(r.get("total",0)); passed=int(r.get("passed",0))
    counts=Counter(c["status"] for c in r.get("cases",[]))
    if r.get("tag")=="same_index":
        diagnosis="The checker observed a valid target condition using the same position twice. Two distinct positions are required."
        action="Start the inner loop at i + 1 and retest all cases."
        confidence="Verified same-index error"
    elif r["verdict"]=="Accepted":
        diagnosis=f"Your result matched {passed} of {total} executed cases."
        action="Explain your approach and test edge cases. Passing tests does not independently verify time complexity or mastery."
        confidence="Verified test result"
    elif r["verdict"]=="Compile error":
        diagnosis="The C++ compiler rejected the function; no tests ran."
        action="Read the compiler message, correct the syntax or types, and submit again."
        confidence="Compiler result"
    elif r["verdict"]=="Invalid code":
        diagnosis="The restricted local editor rejected a token or input before compilation."
        action="Use a supported function body and check the displayed validation message."
        confidence="Input validation"
    elif r["verdict"]=="Judge unavailable":
        diagnosis="The local grader could not run; no reliable correctness judgment is available."
        action="Restart the local app or check the macOS compiler/sandbox."
        confidence="Infrastructure result"
    elif counts.get("Time limit"):
        diagnosis=f"{counts['Time limit']} case(s) timed out; this does not prove a particular algorithmic complexity."
        action="Check whether loops advance and terminate, and compare against the reference complexity target."
        confidence="Verified timeout"
    elif counts.get("Runtime error"):
        diagnosis=f"{counts['Runtime error']} case(s) exited unsuccessfully; the specific cause is not established."
        action="Check bounds, empty containers, null pointers and loop termination."
        confidence="Verified runtime result"
    else:
        diagnosis=f"{total-passed} of {total} executed cases did not match the expected result. The exact logical cause is not established."
        action=tip
        confidence="Verified mismatch; suggested debugging step"
    example=next((c for c in r.get("cases",[]) if "data" in c),None)
    measured=[c["runtime_ns"] for c in r.get("cases",[]) if type(c.get("runtime_ns")) is int and c["runtime_ns"]>=0]
    runtime={"median_us":round(median(measured)/1000,3),"max_us":round(max(measured)/1000,3),
             "total_us":round(sum(measured)/1000,3),"count":len(measured),
             "correctness":r.get("verdict"),"input_sizes":[c.get("input_size") for c in r.get("cases",[]) if type(c.get("runtime_ns")) is int]} if measured else None
    return {"concept":concept,"reviewed_tip":tip,"diagnosis":diagnosis,"next_step":action,"runtime":runtime,
            "confidence":confidence,"pass_percent":round(100*passed/total,1) if total else None,
            "reference_complexity":task.target,"counts":dict(counts),"public_example":example,"cases":r.get("cases",[]),"structure":r.get("structure"),"coach":r.get("coach")}

def summarize(task,records,history_limit=10):
    """Only records authorized for learning analytics are passed here."""
    entries=[]
    for row in records:
        try:
            import json
            r=json.loads(row["result"])
            a=outcome_analysis(task,r)
        except (ValueError,KeyError,TypeError):
            continue
        entries.append({"id":row["id"],"source_code":row.get("source_code"),"verdict":r["verdict"],"passed":r.get("passed",0),"total":r.get("total",0),
                        "score":a["pass_percent"],"hint":bool(row["hint"]),"created":row["created"],
                        "tag":r.get("tag"),"analysis":a})
    first=entries[0] if entries else None
    latest=entries[-1] if entries else None
    accepted=[e for e in entries if e["verdict"]=="Accepted"]
    unassisted=any(not e["hint"] for e in accepted)
    recovered=any(e["verdict"]=="Accepted" and any(x["verdict"]!="Accepted" for x in entries[:i]) for i,e in enumerate(entries))
    scores=[e["score"] for e in entries if e["score"] is not None]
    progression=round(scores[-1]-scores[0],1) if len(scores)>=2 else None
    concept,tip=guide(task)
    return {"id":task.id,"title":task.title,"topic":task.topic,"phase":task.phase,
      "concept":concept,"reviewed_tip":tip,"reference_complexity":task.target,
      "attempts":len(entries),"accepted_attempts":len(accepted),"first":first,"latest":latest,
      "best_score":max(scores,default=None),"progression":progression,"independent_pass":unassisted,
      "recovered":recovered,"history":list(reversed(entries if history_limit is None else entries[-history_limit:]))}
