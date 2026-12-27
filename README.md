<div align="center">

# MTAI · Olimpiada matematikasi

**Masalani qanday yechamiz? Har bir qadamni qanday asoslaymiz?**

[Ilk dars](lessons/01-algebra.md) · [Barcha darslar](lessons/README.md) · [O‘qituvchilar uchun](lessons/oqituvchi.md) · [Yo‘l xaritasi](docs/ROADMAP.md) · [EMTAI research](docs/EMTAI.md)

</div>

**MTAI** matematika olimpiadalariga tayyorlanayotgan o‘quvchilar va ularning
ustozlari uchun o‘zbek tilida bepul darslar tayyorlaydi. Darslarni shu yerda
o‘qishingiz mumkin. Mashqlar uchun qog‘oz va qalam yetarli.

## Birinchi masala

Ikki haqiqiy sonning yig‘indisi 10 ga teng. Ularning ko‘paytmasi 25 dan
katta bo‘lishi mumkinmi?

<details>
<summary>Ishora</summary>

Sonlarni $5+t$ va $5-t$ ko‘rinishida yozing. Ularning ko‘paytmasi $t$
o‘zgarganda qanday o‘zgaradi?

</details>

<details>
<summary>Isbotni ko‘rish</summary>

Birinchi son $5+t$ bo‘lsa, ikkinchisi $10-(5+t)=5-t$ bo‘ladi. Demak,

$$
(5+t)(5-t)=25-t^2\leq 25.
$$

Har qanday haqiqiy sonning kvadrati manfiy bo‘lmaydi. Shuning uchun
ko‘paytma 25 dan katta bo‘la olmaydi. U faqat $t=0$ bo‘lganda, ya’ni
ikkala son ham 5 ga teng bo‘lganda 25 ga teng bo‘ladi.

</details>

[1-darsda](lessons/01-algebra.md) shu g‘oyani boshqa tengsizliklarda ham sinab ko‘ring.

## Darslar

| Dars | Asosiy savol |
| --- | --- |
| [01 · Algebra](lessons/01-algebra.md) | Kvadrat yordamida tengsizlikni qanday isbotlaymiz? |
| [02 · Sonlar nazariyasi](lessons/02-sonlar-nazariyasi.md) | Qoldiqlar yordamida nimani aniqlay olamiz? |
| [03 · Kombinatorika](lessons/03-kombinatorika.md) | Qanday qilib barcha imkoniyatlarni sanamasdan xulosa chiqaramiz? |
| [04 · Geometriya](lessons/04-geometriya.md) | Teng burchaklardan teng kesmalarga qanday o‘tamiz? |

Darsda tushunarsiz joy bormi? [Savol bering yoki mavzu taklif qiling](https://github.com/OlympiadMathAI/MTAI/issues/new?template=dars.yml).

## Ikki yo‘nalish

**[MTAI](lessons/README.md)** — o‘zbek tilida darslar, mustaqil mashqlar
va matematika to‘garaklari uchun qo‘llanmalar.

**[EMTAI](docs/EMTAI.md)** — loyihaning tajriba va tadqiqot yo‘nalishi.
Bu yerda **E** harfi *Experimental* so‘zini bildiradi. Kichik til modeli
isbotning qaysi qadami qachon to‘g‘ri ekanini o‘rgana oladimi?

### EMTAI · Experimental MTAI

EMTAI develops and tests methods for mathematical reasoning. The current
study asks whether learning from a first incorrect deduction helps Qwen
write complete proofs on unfamiliar problems. The technical work includes
model training, controlled comparisons, and formal proof checking with Lean 4.

[Research question](docs/EMTAI.md) · [Experiments and results](docs/evaluations/README.md) · [Run the solver](docs/getting-started.md) · [Roadmap](docs/ROADMAP.md) · [Contribute](CONTRIBUTING.md)
