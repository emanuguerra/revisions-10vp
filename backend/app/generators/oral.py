"""Speaking practice for the oral TS (English and German units, level A2).

The question is read aloud by the browser (`say`); the student answers into the microphone
(the browser writes down what it hears) or types. The answer is checked like a written one,
with the expected ideas of the item (app/rubric.py): the keywords are words of the language
practised (an activity, a reason with because / weil, a time word...). It is a speaking
helper, not an examiner: the model answer is always shown, and read aloud, at the end.

Items:
    oral     {key, category, question, fr?, ideas, pass?, min_words?, model}
             one examiner question (also used for topic cards: kind "theme", with `prompts`)
    roleplay {key, title, card (the student's role, in French), partner, turns: [{say, task,
             ideas, pass?, model}]}: a dialogue; questions of the same mission follow the turns
             of one card, so a test plays a whole role-play
"""
from __future__ import annotations

from .base import GenContext, Generated, esc, register

MIC = ('<small class="muted" style="display:block;margin-top:8px">🎤 Réponds à voix haute (bouton micro), '
       'ou écris ta réponse. Une ou deux phrases complètes.</small>')


def _rubric(ctx: GenContext, *, prompt: str, say: str, ideas: list[dict], need: int, min_words: int,
            model: str, hint: str, key: str, explain_extra: str = "") -> Generated:
    return Generated(
        kind="text", category=ctx.title, long=True, oral=True, check="rubric", max_tries=2,
        prompt=prompt, say=say,
        answer={"ideas": ideas, "pass": need, "min_words": min_words},
        hint=hint, speak=model, item_key=key,
        explain=f"{explain_extra}<p><strong>Exemple de réponse :</strong> {esc(model)}</p>",
    )


@register("oral.question")
def question(ctx: GenContext) -> Generated:
    """An examiner question (kind "oral"), or a topic card to talk about (kind "theme")."""
    it = ctx.pick_item(ctx.params.get("kind", "oral"))
    n = len(it["ideas"])
    need = it.get("pass", max(1, (n + 1) // 2))
    prompts = it.get("prompts")
    if prompts:  # topic card: talk for a minute with the help of the questions
        card = "".join(f"<li>{esc(p)}</li>" for p in prompts)
        prompt = (f'<div class="doc"><strong>{esc(it["question"])}</strong><ul>{card}</ul></div>'
                  '<small class="muted">Parle environ une minute : réponds à toutes les questions de la carte, '
                  'donne ton avis et une raison.</small>' + MIC)
        say = it["question"] + ". " + " ".join(prompts)
    else:
        prompt = f'<p class="oral-q">🔊 <strong>{esc(it["question"])}</strong></p>'
        if it.get("fr"):
            prompt += f'<small class="muted">({esc(it["fr"])})</small>'
        prompt += MIC
        say = it["question"]
    hint = "Pense à : " + " · ".join(i["hint"] for i in it["ideas"] if i.get("hint"))
    return _rubric(ctx, prompt=prompt, say=say, ideas=it["ideas"], need=need,
                   min_words=it.get("min_words", 25 if prompts else 4), model=it["model"], hint=hint, key=it["key"])


@register("oral.roleplay")
def roleplay(ctx: GenContext) -> Generated:
    """One turn of a role-play; within a mission the turns of a card follow each other."""
    cards = ctx.items.get("roleplay", [])
    if not cards:
        raise LookupError("no roleplay items in this unit")
    card, turn = None, 0
    if ctx.forced_item and ":" in ctx.forced_item:
        k, i = ctx.forced_item.rsplit(":", 1)
        card = next((c for c in cards if c["key"] == k), None)
        turn = int(i) if card and i.isdigit() and int(i) < len(card["turns"]) else 0
    if card is None:  # go on with a card already started in this mission
        for c in cards:
            done = [i for i in range(len(c["turns"])) if f"{c['key']}:{i}" in ctx.exclude]
            if done and len(done) < len(c["turns"]):
                card, turn = c, max(done) + 1
                break
    if card is None:
        fresh = [c for c in cards if f"{c['key']}:0" not in ctx.exclude] or cards
        card, turn = ctx.pick(fresh), 0
    t = card["turns"][turn]
    before = "".join(f'<p class="dlg"><strong>{esc(card["partner"])} :</strong> {esc(p["say"])}<br>'
                     f'<span class="muted">Toi (exemple) : {esc(p["model"])}</span></p>' for p in card["turns"][:turn])
    prompt = (f'<div class="doc"><strong>🎭 {esc(card["title"])}</strong> · réplique {turn + 1} / {len(card["turns"])}'
              f'<br>{esc(card["card"])}</div>{before}'
              f'<p class="oral-q">🔊 <strong>{esc(card["partner"])} :</strong> {esc(t["say"])}</p>'
              f'<p>👉 <strong>{esc(t["task"])}</strong></p>' + MIC)
    n = len(t["ideas"])
    hint = "Pense à : " + " · ".join(i["hint"] for i in t["ideas"] if i.get("hint"))
    return _rubric(ctx, prompt=prompt, say=t["say"], ideas=t["ideas"], need=t.get("pass", max(1, (n + 1) // 2)),
                   min_words=t.get("min_words", 3), model=t["model"], hint=hint, key=f"{card['key']}:{turn}")
