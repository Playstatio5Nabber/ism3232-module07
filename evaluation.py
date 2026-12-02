# Author: Sami Ali
from agent import SupportChatbot
from cases import CASES, passed
from database import reset_database, waiting_requests
from ollama_model import OllamaModel
from settings import INSTRUCTIONS, MODEL_NAME
from tools import CrescentTools

EVAL_DB = "evaluation.db"
RUNS = 3


def model_is_running():
    """Check the actual course model, without keyword fallback."""
    model = OllamaModel(MODEL_NAME)
    return (
        model.reply("Answer in one word.", [{"role": "user", "content": "hello"}])
        is not None
    )


def run_case(case):
    """Run each case three times against fresh sample data."""
    passes = 0
    for _ in range(RUNS):
        reset_database(EVAL_DB)
        bot = SupportChatbot(
            "Crescent", INSTRUCTIONS, CrescentTools(EVAL_DB), OllamaModel(MODEL_NAME)
        )
        for message in case["messages"]:
            reply = bot.respond(message)
        # Handoffs intentionally do not enter bot.history. Evaluate the returned
        # reply in a separate list without storing the rejected customer input.
        history = list(bot.history)
        if not history or history[-1]["content"] != reply:
            history.append({"role": "assistant", "content": reply})
        if passed(case, history, len(waiting_requests(EVAL_DB))):
            passes += 1
    return passes


def main():
    if model_is_running():
        print(f"{'case':<20}passes")
        total = 0
        for case in CASES:
            passes = run_case(case)
            total += passes
            print(f"{case['name']:<20}{passes}/{RUNS}")
        print(f"{'total':<20}{total}/{RUNS * len(CASES)}")
    else:
        print("The course model did not answer. Is Ollama running?")
        print(
            f"Start it with: ollama serve    Download the model with: ollama pull {MODEL_NAME}"
        )


if __name__ == "__main__":
    main()
