from core.stt import transcribe_once
from core.tts import speak
from core.nlu import detect_intent, extract_entities
from core.menu_lookup import find_dishes
from core.response_gen import suggest_response
from core.faqs import answer_or_none
from core.state import Ctx
from logger import log_turn  # <-- ADDED

def ask(msg: str):
    print("BOT:", msg)
    speak(msg)

def hear() -> str:
    text = transcribe_once() or ""
    print("USR:", text)
    return text

def run():
    ctx = Ctx()
    greeting = "Hello! Welcome to SpiceNest. What are you in the mood for today?"
    # Log the very first bot message (no user yet)
    log_turn(user_text="", intent="bot.greet", ents={}, response=greeting)
    ask(greeting)

    last_suggestions = None

    while True:
        user = (hear() or "").strip()
        if not user:
            resp = "Sorry, I didn’t catch that. Do you prefer Chinese, Fast Food, or Thali?"
            log_turn(user_text=user, intent="noinput", ents={}, response=resp)
            ask(resp)
            continue

        # quick voice commands (exit/cart/checkout)
        low = user.lower()
        if low in ("exit", "quit", "stop"):
            resp = "Goodbye! Have a great day."
            log_turn(user_text=user, intent="session.end", ents={}, response=resp)
            ask(resp)
            break

        if "view cart" in low or "show cart" in low:
            resp = ("In your cart: " + ", ".join(ctx.cart) + ". Say checkout when you’re ready.") if ctx.cart \
                   else "Your cart is empty. Would you like a recommendation?"
            log_turn(user_text=user, intent="cart.view", ents={}, response=resp)
            ask(resp)
            continue

        if "remove" in low and ctx.cart:
            removed = ctx.cart.pop()
            resp = f"Removed {removed}. Anything else?"
            log_turn(user_text=user, intent="cart.remove", ents={"removed": removed}, response=resp)
            ask(resp)
            continue

        if "checkout" in low:
            if not ctx.cart:
                resp = "Your cart is empty. Would you like me to add something first?"
                log_turn(user_text=user, intent="checkout.start.empty", ents={}, response=resp)
                ask(resp)
                continue
            resp = "To confirm, your order is: " + ", ".join(ctx.cart) + ". Should I place it?"
            log_turn(user_text=user, intent="checkout.start", ents={"cart": list(ctx.cart)}, response=resp)
            ask(resp)

            confirm = (hear() or "").strip().lower()
            if any(x in confirm for x in ("yes", "place", "confirm")):
                placed = ", ".join(ctx.cart)
                ctx.cart.clear()
                resp = f"Great! Your order has been placed for: {placed}. Anything else?"
                log_turn(user_text=confirm, intent="checkout.confirm", ents={}, response=resp)
                ask(resp)
            else:
                resp = "Okay, I won’t place it. Would you like to add or remove items?"
                log_turn(user_text=confirm, intent="checkout.cancel", ents={}, response=resp)
                ask(resp)
            continue

        # NLU
        intent = detect_intent(user)
        ents = extract_entities(user)
        # merge into context
        ctx.category = ctx.category or ents.get("category")
        ctx.taste |= ents.get("taste", set())
        ctx.budget = ctx.budget or ents.get("budget", False)
        if ents.get("max_price") is not None:
            ctx.max_price = ents["max_price"]

        # FAQ
        if intent == "faq.query":
            ans = answer_or_none(user)
            resp = ans or "Let me check that for you. Meanwhile, would you like a recommendation?"
            log_turn(user_text=user, intent=intent, ents=ents, response=resp)
            ask(resp)
            continue

        # Menu recommendations
        if intent in ("menu.query", "fallback", "chitchat"):
            if not ctx.category:
                resp = "Great—do you prefer Chinese, Fast Food, or Thali?"
                log_turn(user_text=user, intent="ask.category", ents=ents, response=resp)
                ask(resp)
                continue
            df = find_dishes(ctx.category, ctx.taste, ctx.budget, ctx.max_price)
            last_suggestions = df
            resp = suggest_response(ctx.category, df)
            log_turn(user_text=user, intent=intent, ents=ents, response=resp)
            ask(resp)
            continue

        # Add to cart
        if intent == "menu.order":
            added = False
            if last_suggestions is not None:
                u = low
                for _, r in last_suggestions.iterrows():
                    name = str(r["dish_name"]).lower()
                    if name in u or name.split()[0] in u:
                        ctx.cart.append(r["dish_name"])
                        added = True
                        break
            resp = ("Added to your order. Say 'view cart' or 'checkout' anytime."
                    if added else "Which dish should I add?")
            log_turn(user_text=user, intent=intent, ents={"added": added, "cart": list(ctx.cart)}, response=resp)
            ask(resp)
            continue

        # Booking (stub)
        if intent == "booking.create":
            resp = "Sure — for how many people and what time?"
            log_turn(user_text=user, intent=intent, ents=ents, response=resp)
            ask(resp)
            continue

if __name__ == "__main__":
    run()
