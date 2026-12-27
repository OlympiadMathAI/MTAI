# MTAI va EMTAI · Yo‘l xaritasi

[MTAI darslari](../lessons/README.md) · [O‘qituvchilar uchun](../lessons/oqituvchi.md) · [EMTAI research](EMTAI.md) · [Loyiha holati](STATUS.md)

GitHub · [MTAI](https://github.com/OlympiadMathAI/MTAI/tree/MTAI) · [EMTAI](https://github.com/OlympiadMathAI/MTAI/tree/EMTAI) · [Hissa qo‘shish](../CONTRIBUTING.md)

## MTAI · O‘zbek tilida olimpiada matematikasi

Maqsadimiz o‘quvchi masalani mustaqil tahlil qila olishi, yechim topishi va
har bir qadamini boshqalarga tushuntira olishidir. Darslardan mustaqil
tayyorgarlikda ham, matematika to‘garagida ham foydalanish mumkin.

| Bosqich | Nima qilamiz? | Qachon tayyor deb hisoblaymiz? |
| --- | --- | --- |
| Tayyor · Kirish darslari | [To‘rtta dars](../lessons/README.md) va [bir mashg‘ulot rejasi](../lessons/oqituvchi.md) | Har bir darsda isbot, odatiy xato va yechimlari bilan ikkita mashq bor. |
| Navbatdagi ish · Fikr-mulohaza | O‘quvchilar qaysi qadamda qiynalishini va ustozlar qanday misollarni so‘rashini yig‘amiz. | Savollarni darslar bo‘yicha guruhlab, tushuntirish va mashqlarni qayta ko‘rib chiqamiz. |
| Keyingi mavzular | Algebraik baholashlar, bo‘linuvchanlik, invariantlar va aylanaga ichki chizilgan burchaklarni ko‘rib chiqamiz. | Har bir yangi darsda kerakli bilimlar, bosqichma-bosqich isbot va mustaqil mashqlar bo‘ladi. |
| Aralash mashg‘ulotlar | Usulni o‘quvchining o‘zi tanlaydigan masalalar to‘plamini tuzamiz. | Masalalar, alohida ishoralar, to‘liq yechimlar va muhokama savollarini birga e’lon qilamiz. |

[Tushunarsiz qadamni ko‘rsating yoki mavzu taklif qiling](https://github.com/OlympiadMathAI/MTAI/issues/new?template=dars.yml).
Takliflar hammaga ko‘rinadi. Iltimos, shaxsiy ma’lumotlaringizni yozmang.

## EMTAI · Experimental MTAI

**Can a small language model learn when a proof step applies and use that
knowledge to finish an unfamiliar proof?** EMTAI owns the model implementation,
experiments and evaluation. See the [research overview](EMTAI.md) and the
[detailed research plan and history](EMTAI-ROADMAP.md).

| Stage | Work | Decision |
| --- | --- | --- |
| Completed | [Proof 001](evaluations/proof-001.md) missed promotion. [Proof 002](evaluations/proof-002.md) stopped at development. | Keep Run 001 as the default solver. Both studies remain closed. |
| In preparation | [Step 001](evaluations/step-001.md) has 24 proposed training questions. Collect original Qwen attempts and locate the first invalid deduction after a sound argument. | Retain only cases where reviewers can explain why changing a hypothesis reverses the valid step. |
| Planned | Register fresh problem families, budgets, selection rules and stop conditions. Compare original Qwen, supervised correct steps and step-level preference training. | Grade complete unaided proofs blind. Report paired outcomes by topic and difficulty. Only a passing development result can open the new locked panel. |
| Conditional | Repeat the method on a larger model with new data and its own baselines. | Proceed only after a successful locked comparison. Report tool-assisted results separately throughout. |

## How the two branches work together

A misconception from a lesson can suggest a research question. Use a fresh
example to test it. Exclude published exercises, worked answers and public
feedback from held-out evaluations. Keep private submissions and model
responses out of public issues. A research result can inspire a lesson once
its mathematics and Uzbek explanation have been checked independently.

The lesson sequence can grow while an experiment is on hold. Learning
outcomes and model scores are tracked separately. Neither track has a
promised release date or accuracy target.
