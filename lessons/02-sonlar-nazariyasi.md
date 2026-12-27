[MTAI darslari](README.md)

# 02 · Kvadrat son qanday qoldiq beradi?

**Masala.** $82=9^2+1^2$. 83 ni ham ikkita butun sonning kvadratlari yig‘indisi shaklida yozish mumkinmi?

## G‘oya

83 toq, demak, kvadratlardan biri juft, ikkinchisi toq bo‘lishi kerak.
Endi ularni 4 ga bo‘lganda qanday qoldiqlar chiqishini tekshiramiz.

| Son | Uning kvadrati | Kvadratni 4 ga bo‘lgandagi qoldiq |
| --- | --- | --- |
| Juft son $2k$ | $4k^2$ | 0 |
| Toq son $2k+1$ | $4k(k+1)+1$ | 1 |

Bu yerda $k$ istalgan butun son. Jadval juft va toq sonlarning barchasini qamrab oladi.

## Teskarisini faraz qilib isbotlash

Faraz qilaylik, shunday $x$ va $y$ butun sonlar borki, $x^2+y^2=83$.
Kvadratlarni $x^2=4m+r$ va $y^2=4n+s$ deb yozsak, ularning yig‘indisi
$x^2+y^2=4(m+n)+(r+s)$ bo‘ladi. Jadvalga ko‘ra, $r$ va $s$ ning har biri
0 yoki 1 ga teng. Demak, yig‘indini 4 ga bo‘lgandagi qoldiq
$0+0=0$, $0+1=1$ yoki $1+1=2$ bo‘lishi mumkin.

Lekin $83=4\cdot20+3$, ya’ni qoldiq 3. Bitta sonni 4 ga bo‘lganda
ikki xil qoldiq chiqishi mumkin emas. Ziddiyatga keldik. Demak,
**83 ni bunday yig‘indi shaklida yozib bo‘lmaydi**.

**Ko‘p uchraydigan xato.** Qoldiq 0, 1 yoki 2 bo‘lsa, yechim albatta bor deb o‘ylamang.
Masalan, 6 ni 4 ga bo‘lganda qoldiq 2. Lekin 6 dan oshmaydigan kvadratlar faqat 0, 1 va 4.
Ulardan ikkitasini qo‘shib, hatto bir xil kvadratni ikki marta olib ham 6 ni hosil qila olmaymiz.

## Mustaqil mashqlar

**1.** $x^2-y^2=58$ tenglamaning butun sonlarda yechimi yo‘qligini isbotlang.

<details>
<summary>1-mashq uchun ishora</summary>

Ikkita kvadratning qoldiqlarini bir-biridan ayiring. $-1=4\cdot(-1)+3$ ekanini unutmang.

</details>

<details>
<summary>1-mashqning yechimi</summary>

Yechim bor deb faraz qilaylik. Kvadratlarning qoldiqlari bir xil bo‘lsa,
ayirmani 4 ga bo‘lganda qoldiq 0 bo‘ladi. Har xil bo‘lsa, ikki hol bor.
$1-0=1$ uchun qoldiq 1, $0-1=-1$ uchun esa 3 bo‘ladi. Ammo $58=4\cdot14+2$.
Qoldiq 2 bo‘lishi mumkin emas. Demak, butun sonlarda yechim yo‘q.

</details>

**2.** 143 ni uchta butun sonning kvadratlari yig‘indisi shaklida yozib bo‘lmasligini isbotlang.

<details>
<summary>2-mashq uchun ishora</summary>

Bu safar 8 ga bo‘ling. Toq son kvadrati uchun jadvaldagi $k(k+1)$
ko‘paytmaga e’tibor bering. Ketma-ket ikkita butun sondan biri albatta juft.

</details>

<details>
<summary>2-mashqning yechimi</summary>

Bunday yig‘indi mavjud deb faraz qilaylik. Toq sonning kvadrati
$4k(k+1)+1$ ga teng. $k(k+1)$ juft, demak, bu kvadratni 8 ga bo‘lganda
qoldiq 1 bo‘ladi. Juft sonning kvadrati $4k^2$ bo‘lib, $k$ juft bo‘lsa
qoldiq 0, toq bo‘lsa qoldiq 4 bo‘ladi.

143 toq, demak, kvadratlardan yo bittasi, yo uchtasi toq. Uchtasi ham toq bo‘lsa,
qoldiqlar yig‘indisi 3. Bittasi toq bo‘lsa, qoldiqlar yig‘indisi 1, 5 yoki 9 bo‘ladi.
9 ni 8 ga bo‘lganda qoldiq 1. Shunday qilib, 8 ga bo‘lganda faqat 1, 3 yoki 5 qoldiq
chiqishi mumkin. Ammo $143=8\cdot17+7$. Bu ziddiyat farazimizni rad etadi.

</details>

**O‘qituvchi uchun savol.** Nega ikkinchi mashqda 4 ga bo‘lib ko‘rishning o‘zi yetarli emas?

[Keyingi dars · Kombinatorika →](03-kombinatorika.md)
