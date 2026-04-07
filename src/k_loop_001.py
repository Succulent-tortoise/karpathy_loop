import json
from src.config import config
from src.agents import GeneratorAgent, CriticAgent, EvaluatorAgent
from src.utils import logger

def run_cycle(task: str):
    logger.info(f"Starting research cycle for task: {task}")

    generator = GeneratorAgent("generator")
    critic = CriticAgent("critic")
    evaluator = EvaluatorAgent("evaluator")

    # 1. Generate
    gen = generator.generate(task)
    if not gen:
        logger.error("Generator failed.")
        return None, None, None
    print("\n--- GENERATOR ---")
    print(json.dumps(gen, indent=2))

    # 2. Critique
    crit = critic.critique(gen["hypothesis"])
    if not crit:
        logger.error("Critic failed.")
        return gen, None, None
    print("\n--- CRITIC ---")
    print(json.dumps(crit, indent=2))

    # 3. Evaluate
    eval_out = evaluator.evaluate(gen["hypothesis"], crit)
    if not eval_out:
        logger.error("Evaluator failed.")
        return gen, crit, None
    print("\n--- EVALUATOR ---")
    print(json.dumps(eval_out, indent=2))

    return gen, crit, eval_out

def run_with_refinement(task: str, max_iters: int = 2):
    current_task = task

    for i in range(max_iters):
        print(f"\n\n### ITERATION {i+1} ###")
        gen, crit, eval_out = run_cycle(current_task)

        if not gen or not eval_out:
            print("❌ Cycle failed due to LLM error.")
            break

        if eval_out["decision"] != "refine":
            print(f"✅ Decision: {eval_out['decision'].upper()}")
            break

        print("🔄 Decision: REFINE. Starting next iteration...")
        # Feed critique back in
        current_task = f"""
Improve this based on critique:

Original task:
{task}

Critique:
{json.dumps(crit, indent=2)}
"""

if __name__ == "__main__":
    print("=== Karpathy Loop Research System ===")
    while True:
        user_input = input("\nEnter a test prompt (or 'exit'): ")

        if user_input.lower() == "exit":
            print("Exiting...")
            break

        if not user_input.strip():
            continue

        run_with_refinement(user_input, max_iters=config.max_iterations)
