
This is a social media post is below; note - this was not written by Karpathy, but some had taken what he did with auto research (https://github.com/karpathy/autoresearch) and the third party (author of this post) suggested the following: 

The reason autoresearch hit 42,000 GitHub stars in a week is that the architecture ports to anything with a score.

Karpathy built it for ML training. train.py is the code the agent edits. val_bpb is the metric. program.md is the human's research direction. prepare.py is the locked eval harness. Git commit keeps winners, git reset reverts losers.

I ported it to prompt engineering. The mapping took about ten minutes because every component has a direct equivalent.

train.py becomes your skill or system prompt file. val_bpb becomes a pass/fail checklist, 3-6 yes/no questions scored against every output. program.md becomes your instructions to the agent describing what to optimize and what constraints to respect. prepare.py becomes a locked eval script the agent builds once and can never touch again. Git works the same.

The architecture holds because Karpathy made one design choice that almost nobody discusses: he separated the system into exactly four roles. A file that changes. A metric that judges. A direction that guides. And a constraint that locks. Those four roles describe every functional optimization loop in existence. A/B testing. Clinical trials. Lean manufacturing. PDCA. The scientific method itself.

Most AI agent frameworks fail because they blur these boundaries. The agent that writes the code also evaluates the code. The system that sets the goal also measures progress toward it. Autoresearch works because the agent that mutates the file has zero control over how that mutation gets scored.

The prompt engineering version produces the same outputs Karpathy gets. An improved file saved separately, original untouched. A results log showing every round's score. A changelog explaining what the agent tried, what worked, and what didn't. ~12 iterations per hour. ~100 overnight. ~$25 in compute.

The locked eval is the piece most people will skip and the piece that makes everything else work. Without it, the agent optimizes the test instead of optimizing the prompt.

If you can define 3-6 binary criteria for what "good" looks like, you can run this loop on anything. Prompts, email sequences, landing page copy, onboarding flows, support scripts. The Karpathy loop is a universal optimization architecture disguised as an ML tool.

From the screen shot:

FROM ML TRAINING TO SKILL OPTIMIZATION
Karpathy's Repo → Your Version
Same pattern. Different file. You define the strategy. The agent runs the experiments.


I


Karpathy's Repo	Your Version
👨‍💻 train.py<br>the code the agent edits	📄 Your skill, prompt, or system prompt file
📊 val_bpb<br>validation bits per byte	✅ Your pass/fail checklist score (3-6 yes/no questions)
📋 program.md<br>agent instructions	💬 Your prompt to Claude Code describing what to optimize
🔒 prepare.py<br>locked eval harness	🛡️ Eval script — agent builds it, then can never modify it
🔄 git commit / git reset<br>version control	✅❌ Same. Keep winners. Revert losers.





Human writes program.md. Agent writes train.py. You sleep. 🌙



