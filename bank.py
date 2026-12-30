"""Small, hand-authored C++ exercise bank. Each task has sample and hidden tests."""
from dataclasses import dataclass
@dataclass
class Task:
    id: str
    topic: str
    title: str
    description: str
    kind: str
    reference: str
    cases: list
    phase: str = "direct"
    target: str = "O(n)"
    @property
    def starter(self):
        return "return {-1, -1};" if self.kind == "pair" else "return 0;"

TASKS = []
def add(id, topic, title, desc, kind, code, cases, phase="direct", target="O(n)"):
    TASKS.append(Task(id,topic,title,desc,kind,code,cases,phase,target))
# Each case: data, parameter, expected. Pair tasks use ANY valid pair, not a fixed answer.
def pair(id,title,desc,op,phase="direct"):
    predicate = "a[i] + a[j] == k" if op=="sum" else "a[j] - a[i] == k"
    tests = [([2,7,11,15],9,None),([3,3],6,None),([3,4,5],6,None),([-5,9,2],-3,None),([1,4,2,3],5,None)] if op=="sum" else [([1,4,8],3,None),([3,4,5],0,None),([3,3],0,None),([5,2],-3,None),([9,1,4],7,None)]
    add(id,"Arrays",title,desc,"pair",f"for (int i=0; i<a.size(); i++) {{ for (int j=i+1; j<a.size(); j++) {{ if ({predicate}) return {{i,j}}; }} }} return {{-1,-1}};",tests,phase,"O(n²)")
pair("two-sum","Two Sum","Return two distinct zero-based indices whose values sum to k, or {-1,-1} if none. Return indices in ascending order.","sum")
pair("pair-difference","Pair Difference","Return distinct indices i < j with a[j]-a[i] = k, or {-1,-1} if none.","diff")
A="Arrays"
add("array-sum",A,"Array sum","Return the total of all values.","array","long long sum=0; for (int x:a) sum+=x; return sum;",[([2,4,6],0,12),([],0,0),([-2,5],0,3)])
add("array-max",A,"Maximum","Return the largest value; return 0 for an empty array.","array","if (a.empty()) return 0; long long best=a[0]; for (int x:a) if (x>best) best=x; return best;",[([1,9,2],0,9),([-4,-2,-8],0,-2),([],0,0)])
add("array-min",A,"Minimum","Return the smallest value; return 0 for an empty array.","array","if (a.empty()) return 0; long long best=a[0]; for (int x:a) if (x<best) best=x; return best;",[([5,2,7],0,2),([-4,-2],0,-4),([],0,0)])
add("array-count",A,"Count occurrences","Count values equal to k.","array","int count=0; for (int x:a) if (x==k) count++; return count;",[([2,1,2],2,2),([],2,0),([1,2],4,0)])
add("array-search",A,"Linear search","Return the first index of k or -1.","array","for (int i=0;i<a.size();i++) if (a[i]==k) return i; return -1;",[([2,5,1],5,1),([5,5],5,0),([],7,-1)])
add("array-sorted",A,"Is sorted","Return 1 if the array is nondecreasing, otherwise 0.","array","for (int i=1;i<a.size();i++) if (a[i]<a[i-1]) return 0; return 1;",[([1,2,2],0,1),([2,1],0,0),([],0,1)])
S="Strings"
add("str-length",S,"String length","Return the length of s.","string","return s.size();",[("hello",0,5),("",0,0),("a",0,1)])
add("str-vowels",S,"Count vowels","Count lowercase vowels in s.","string","int count=0; for (char c:s) if(c=='a'||c=='e'||c=='i'||c=='o'||c=='u') count++; return count;",[("banana",0,3),("xyz",0,0),("",0,0)])
add("str-palindrome",S,"Palindrome","Return 1 if s reads the same forwards and backwards.","string","for(int i=0;i<s.size()/2;i++) if(s[i]!=s[s.size()-1-i]) return 0; return 1;",[("level",0,1),("abc",0,0),("",0,1)])
add("str-digits",S,"Count digits","Count ASCII digits.","string","int count=0; for(char c:s) if(c>='0'&&c<='9') count++; return count;",[("a1b2",0,2),("123",0,3),("",0,0)])
add("str-upper",S,"Count uppercase","Count uppercase ASCII letters.","string","int count=0; for(char c:s) if(c>='A'&&c<='Z') count++; return count;",[("AbCd",0,2),("ABC",0,3),("abc",0,0)])
add("str-runs",S,"Number of runs","Count contiguous groups of identical characters.","string","if(s.empty()) return 0; int count=1; for(int i=1;i<s.size();i++) if(s[i]!=s[i-1]) count++; return count;",[("aaabbc",0,3),("aaa",0,1),("",0,0)])
add("str-a",S,"Count letter a","Count lowercase a characters.","string","int count=0; for(char c:s) if(c=='a') count++; return count;",[("banana",0,3),("xyz",0,0),("",0,0)])
add("str-change",S,"Adjacent changes","Count adjacent positions containing different characters.","string","int count=0; for(int i=1;i<s.size();i++) if(s[i]!=s[i-1]) count++; return count;",[("abbc",0,2),("aaaa",0,0),("",0,0)])
L="Linked Lists"
add("list-length",L,"List length","Traverse head using next and count nodes.","list","int count=0; while(head){count++;head=head->next;} return count;",[([2,3,5],0,3),([],0,0),([8],0,1)])
add("list-sum",L,"List sum","Sum node values.","list","long long sum=0; while(head){sum+=head->val;head=head->next;} return sum;",[([2,3],0,5),([],0,0),([-2,1],0,-1)])
add("list-find",L,"Find value","Return 1 if k occurs in the list, otherwise 0.","list","while(head){if(head->val==k)return 1;head=head->next;}return 0;",[([1,4,8],4,1),([],4,0),([1],2,0)])
add("list-count",L,"Count matches","Count nodes with value k.","list","int count=0;while(head){if(head->val==k)count++;head=head->next;}return count;",[([1,2,1],1,2),([],1,0),([2],1,0)])
add("list-last",L,"Last node","Return the last value or 0 if empty.","list","if(!head)return 0;while(head->next)head=head->next;return head->val;",[([4,9,3],0,3),([],0,0),([9],0,9)])
add("list-middle",L,"Middle node","Return middle value (second middle for even length), or 0 if empty.","list","if(!head)return 0;ListNode* slow=head;ListNode* fast=head;while(fast&&fast->next){slow=slow->next;fast=fast->next->next;}return slow->val;",[([1,2,3],0,2),([1,2,3,4],0,3),([],0,0)])
add("list-even",L,"Count even nodes","Count node values divisible by 2.","list","int count=0;while(head){if(head->val%2==0)count++;head=head->next;}return count;",[([1,2,4],0,2),([],0,0),([-2,3],0,1)])
add("list-sorted",L,"Sorted list","Return 1 if node values are nondecreasing.","list","while(head&&head->next){if(head->val>head->next->val)return 0;head=head->next;}return 1;",[([1,2,2],0,1),([4,2],0,0),([],0,1)])
K="Stacks"
add("stack-brackets",K,"Balanced parentheses","Return 1 when every open parenthesis is matched in order.","string","stack<char> st;for(char c:s){if(c=='(')st.push(c);else{if(st.empty())return 0;st.pop();}}return st.empty();",[("(())",0,1),("(()",0,0),(")(",0,0),("",0,1)])
add("stack-depth",K,"Maximum depth","Return max nesting depth of a valid parenthesis string.","string","stack<char> st;int best=0;for(char c:s){if(c=='('){st.push(c);if(st.size()>best)best=st.size();}else st.pop();}return best;",[("((()))",0,3),("()()",0,1),("",0,0)])
add("stack-top",K,"Top after pushes","Push each array value; return top or 0 if empty.","array","stack<int> st;for(int x:a)st.push(x);if(st.empty())return 0;return st.top();",[([1,4,7],0,7),([],0,0),([8],0,8)])
add("stack-pop",K,"Top after a pop","Push all values, pop once if possible, return top or 0.","array","stack<int> st;for(int x:a)st.push(x);if(!st.empty())st.pop();if(st.empty())return 0;return st.top();",[([1,4,7],0,4),([8],0,0),([],0,0)])
add("stack-size",K,"Stack size","Push all values, pop up to k values, return remaining size.","array","stack<int> st;for(int x:a)st.push(x);while(k>0&&!st.empty()){st.pop();k--;}return st.size();",[([1,2,3],1,2),([1,2],5,0),([],3,0)])
add("stack-bottom",K,"Stack bottom","Push all values; pop until one remains. Return it or 0.","array","stack<int> st;for(int x:a)st.push(x);while(st.size()>1)st.pop();if(st.empty())return 0;return st.top();",[([9,2,3],0,9),([],0,0),([4],0,4)])
add("stack-sum",K,"Pop and sum","Push all values then sum them by popping.","array","stack<int> st;for(int x:a)st.push(x);long long sum=0;while(!st.empty()){sum+=st.top();st.pop();}return sum;",[([1,3,4],0,8),([],0,0),([-2,1],0,-1)])
add("stack-cancel",K,"Cancel adjacent equal values","Use a stack: equal adjacent values cancel; return remaining count.","array","stack<int> st;for(int x:a){if(!st.empty()&&st.top()==x)st.pop();else st.push(x);}return st.size();",[([1,2,2,1],0,0),([1,1,2],0,1),([],0,0)])
T="Trees"
# Complete binary trees, level-order input. Recursive helper search/count via an iterative stack of pointers.
add("tree-root",T,"Root value","Return root value, or 0 for empty tree.","tree","if(!root)return 0;return root->val;",[([8,4,9],0,8),([],0,0),([1],0,1)])
add("tree-size",T,"Count nodes","Return number of nodes using a stack traversal.","tree","if(!root)return 0;stack<TreeNode*> st;st.push(root);int count=0;while(!st.empty()){TreeNode* node=st.top();st.pop();count++;if(node->left)st.push(node->left);if(node->right)st.push(node->right);}return count;",[([1,2,3,4],0,4),([],0,0),([3],0,1)])
add("tree-sum",T,"Tree sum","Return sum of node values.","tree","if(!root)return 0;stack<TreeNode*> st;st.push(root);long long sum=0;while(!st.empty()){TreeNode* node=st.top();st.pop();sum+=node->val;if(node->left)st.push(node->left);if(node->right)st.push(node->right);}return sum;",[([1,2,3],0,6),([],0,0),([-2,3],0,1)])
add("tree-leaves",T,"Leaf count","Count nodes that have no children.","tree","if(!root)return 0;stack<TreeNode*> st;st.push(root);int count=0;while(!st.empty()){TreeNode* node=st.top();st.pop();if(!node->left&&!node->right)count++;if(node->left)st.push(node->left);if(node->right)st.push(node->right);}return count;",[([1,2,3,4],0,2),([],0,0),([5],0,1)])
add("tree-find",T,"Search tree","Return 1 if any node has value k.","tree","if(!root)return 0;stack<TreeNode*> st;st.push(root);while(!st.empty()){TreeNode* node=st.top();st.pop();if(node->val==k)return 1;if(node->left)st.push(node->left);if(node->right)st.push(node->right);}return 0;",[([8,2,3],3,1),([],1,0),([4,2],8,0)])
add("tree-max",T,"Tree maximum","Return maximum value or 0 for empty.","tree","if(!root)return 0;stack<TreeNode*> st;st.push(root);long long best=root->val;while(!st.empty()){TreeNode* node=st.top();st.pop();if(node->val>best)best=node->val;if(node->left)st.push(node->left);if(node->right)st.push(node->right);}return best;",[([2,8,1],0,8),([],0,0),([-2,-3],0,-2)])
add("tree-left",T,"Leftmost node","Follow left pointers; return last value or 0 for empty.","tree","if(!root)return 0;while(root->left)root=root->left;return root->val;",[([8,4,9,2],0,2),([],0,0),([3],0,3)])
add("tree-right",T,"Rightmost node","Follow right pointers; return last value or 0 for empty.","tree","if(!root)return 0;while(root->right)root=root->right;return root->val;",[([8,4,9,2],0,9),([],0,0),([3],0,3)])
pair("pair-budget","Pair Budget","Choose two different items whose prices total the budget k. Return indices i<j or {-1,-1}.","sum","transfer")
pair("pair-discount","Pair Discount","Find two distinct items whose price difference is k.","diff","transfer")
pair("pair-delayed","Delayed pair practice","Find two different booking slots whose values sum to k.","sum","delayed")
pair("pair-delayed-2","Delayed difference practice","Find distinct slots with the requested difference.","diff","delayed")
# Reassessment exercises use novel inputs instead of reusing direct examples.
BANK={t.id:t for t in TASKS}
BANK["pair-budget"].cases=[([12,5,8,4],13,None),([6,6],12,None),([9,4,2],18,None),([3,8,10],11,None)]
BANK["pair-discount"].cases=[([10,7,2],-3,None),([8,8],0,None),([12],0,None),([1,9],2,None)]
BANK["pair-delayed"].cases=[([4,20,11,6],17,None),([7,7],14,None),([1,2],9,None)]
BANK["pair-delayed-2"].cases=[([6,1,7],6,None),([2,2],0,None),([8,3],4,None)]

# Adaptive extension: 10 harder, separately labelled exercises. 40 direct tasks stay unchanged.
add("array-subarray-sum",A,"Subarray Sum Equals K","Count contiguous nonempty subarrays with sum k (negative numbers allowed).","array","unordered_map<long long,int> mp;mp[0]=1;long long sum=0,count=0;for(int x:a){sum+=x;if(mp.count(sum-k))count+=mp[sum-k];mp[sum]++;}return count;",[([1,1,1],2,2),([1,-1,0],0,3),([],0,0),([3,-2,2,1],3,3)],"challenge","O(n) average")
add("array-longest-distinct",A,"Longest Distinct Subarray","Return maximum length of a contiguous subarray with no repeated values.","array","unordered_map<int,int> mp;int left=0,best=0;for(int j=0;j<a.size();j++){if(mp.count(a[j]))left=max(left,mp[a[j]]+1);mp[a[j]]=j;best=max(best,j-left+1);}return best;",[([1,2,1,3],0,3),([5,5,5],0,1),([],0,0),([1,2,3,4],0,4)],"challenge","O(n) average")
add("str-longest-distinct",S,"Longest Unique Substring","Return length of longest substring without repeated characters.","string","unordered_map<char,int> mp;int left=0,best=0;for(int j=0;j<s.size();j++){if(mp.count(s[j]))left=max(left,mp[s[j]]+1);mp[s[j]]=j;best=max(best,j-left+1);}return best;",[("abcabcbb",0,3),("bbbbb",0,1),("",0,0),("pwwkew",0,3)],"challenge","O(n) average")
add("str-longest-k",S,"Longest Substring with K Distinct","Return maximum contiguous substring length with at most k distinct characters; if k=0, return 0.","string","if(k<=0)return 0;unordered_map<char,int> freq;int left=0,best=0;for(int j=0;j<s.size();j++){freq[s[j]]++;while(freq.size()>k){freq[s[left]]--;if(freq[s[left]]==0)freq.erase(s[left]);left++;}best=max(best,j-left+1);}return best;",[("eceba",2,3),("aa",1,2),("abc",0,0),("",2,0)],"challenge","O(n) average")
add("list-kth-end",L,"Kth Node from End","Return value of kth node from the end (k starts at 1); return 0 if k is invalid.","list","if(k<=0)return 0;ListNode* fast=head;ListNode* slow=head;for(int i=0;i<k;i++){if(!fast)return 0;fast=fast->next;}while(fast){fast=fast->next;slow=slow->next;}return slow?slow->val:0;",[([1,2,3,4],2,3),([7],1,7),([2],2,0),([],1,0),([1,2],0,0)],"challenge","O(n)")
add("list-palindrome",L,"Linked List Palindrome","Return 1 if list values form a palindrome; empty list is a palindrome.","list","vector<int> a;while(head){a.push_back(head->val);head=head->next;}for(int i=0;i<a.size()/2;i++)if(a[i]!=a[a.size()-1-i])return 0;return 1;",[([1,2,2,1],0,1),([1,2],0,0),([],0,1),([3,2,3],0,1)],"challenge","O(n)")
add("stack-next-greater",K,"Next Greater Count","Count elements that have a strictly greater element somewhere to their right. Use a monotonic stack.","array","stack<int> st;int count=0;for(int x:a){while(!st.empty()&&st.top()<x){st.pop();count++;}st.push(x);}return count;",[([2,1,3],0,2),([4,3,2],0,0),([1,1,2],0,2),([],0,0)],"challenge","O(n) amortized")
add("stack-longest-valid",K,"Longest Valid Parentheses","Return length of the longest contiguous balanced-parentheses substring.","string","stack<int> st;st.push(-1);int best=0;for(int i=0;i<s.size();i++){if(s[i]=='(')st.push(i);else{st.pop();if(st.empty())st.push(i);else best=max(best,i-st.top());}}return best;",[("(()",0,2),(")()())",0,4),("",0,0),("()(())",0,6)],"challenge","O(n)")
add("tree-height",T,"Tree Height","Return number of levels in the complete binary tree; 0 for empty.","tree","if(!root)return 0;queue<TreeNode*> q;q.push(root);int depth=0;while(!q.empty()){int n=q.size();for(int i=0;i<n;i++){TreeNode* node=q.front();q.pop();if(node->left)q.push(node->left);if(node->right)q.push(node->right);}depth++;}return depth;",[([1,2,3,4],0,3),([],0,0),([5],0,1),([1,2,3],0,2)],"challenge","O(n)")
add("tree-max-level",T,"Maximum Level Sum","Return maximum sum of node values on any one level; 0 for empty. Values may be negative.","tree","if(!root)return 0;queue<TreeNode*> q;q.push(root);long long best=root->val;while(!q.empty()){int n=q.size();long long sum=0;for(int i=0;i<n;i++){TreeNode* node=q.front();q.pop();sum+=node->val;if(node->left)q.push(node->left);if(node->right)q.push(node->right);}if(sum>best)best=sum;}return best;",[([1,7,0,7,-8],0,7),([-5,-2,-3],0,-5),([],0,0),([10,2,3],0,10)],"challenge","O(n)")
BANK.update({t.id:t for t in TASKS})
# Hashing is the stronger reviewed target for each distinct-pair task.
for t in TASKS:
    if t.kind=="pair":
        complement="a[j]-k" if t.id in ("pair-difference","pair-discount","pair-delayed-2") else "k-a[j]"
        t.reference=f"unordered_map<int,int> mp; for(int j=0;j<a.size();j++){{int target={complement};if(mp.count(target))return {{mp[target],j}};mp[a[j]]=j;}}return {{-1,-1}};"
        t.target="O(n) average, O(n) space"
BANK["tree-root"].target="O(1)"
BANK["tree-left"].target=BANK["tree-right"].target="O(h)"
