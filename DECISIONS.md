# MiniScribe � Project Faislay

## Faisla: Evaluation Strategy

**Tareekh:** 2026-12-01

**Faisla:**
Exact-Match Evaluation ko primary automated metric rakhenge.
Jab wording alag ho, lekin meaning same ho, to human review se check karenge.

**Wajah:**
Testing ke dauran Qwen 2.5 1.5B local model ne do aise sentences ko different kaha jin ka meaning same tha.

**Misal:**
- Expected: Patient reports coughing for three days.
- Predicted: Patient reports a three-day history of coughing.

Dono sentences ka meaning same hai, lekin AI Judge ne `equivalent: false` return kiya.

**Natija:**
Chhota local model Semantic Evaluation ke liye itna reliable nahi nikla ke uske faislay par poora bharosa kiya ja sake.

AI Judge ka result final proof nahi hoga. Zaroorat par human review ki jayegi.