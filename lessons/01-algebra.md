[MTAI darslari](README.md)

# 01 · To‘la kvadrat ajratish

**Masala.** Bog‘bon 36 metr to‘r bilan to‘g‘ri to‘rtburchak shaklidagi
gulzorning to‘rt tomonini o‘ramoqchi. U hamma to‘rni ishlatsa, gulzorning
yuzi eng ko‘pi bilan necha kvadrat metr bo‘ladi?

Tomonlari 6 m va 12 m bo‘lsa, gulzorning yuzi 72 m² bo‘ladi. Tomonlari
8 m va 10 m bo‘lsa, yuzi 80 m² ga yetadi. Ikkala tomon ham 9 m bo‘lsa, 81 m² chiqadi.
Bundan kattaroq yuzaga erishish mumkinmi?

## G‘oya

Taxminimizni tekshirish uchun 81 dan gulzor yuzini ayiramiz. Ayirmani
to‘la kvadrat shaklida yoza olsak, uning manfiy bo‘lmasligini bilamiz.

## Isbot

Gulzorning bir tomoni $x$ metr bo‘lsin. Perimetrning yarmi 18 metr,
demak, ikkinchi tomoni $18-x$ metr. Gulzorning yuzi $S=x(18-x)$ bo‘ladi.

$$
81-S=81-x(18-x)=x^2-18x+81=(x-9)^2.
$$

Har qanday haqiqiy sonning kvadrati manfiy bo‘lmagani uchun $S\le 81$.
Tenglik faqat $x=9$ bo‘lganda bajariladi. Bu holda ikkinchi tomon ham
9 metr bo‘ladi. Demak, **eng katta yuza 81 m²** va unga kvadrat shaklidagi
gulzorda erishiladi.

**Ko‘p uchraydigan xato.** Bir nechta o‘lchamni sinab ko‘rib, eng yaxshi
natijani javob deb olish oson. Ammo tomon uzunligi 8,9 metr ham bo‘lishi
mumkin. Yuqoridagi isbot barcha mumkin bo‘lgan uzunliklarni qamrab oladi.

## Mustaqil mashqlar

**1.** $x$ haqiqiy son bo‘lsa, $x^2-14x+53$ ifodaning eng kichik
qiymatini toping. Unga qachon erishiladi?

<details>
<summary>1-mashq uchun ishora</summary>

$(x-a)^2=x^2-2ax+a^2$ tenglikka qarang. $-2ax=-14x$ bo‘lishi uchun $a$ ni qanday tanlaysiz?

</details>

<details>
<summary>1-mashqning yechimi</summary>

$x^2-14x+53=(x-7)^2+4\ge 4$. Kvadrat faqat $x=7$ bo‘lganda nolga
teng. Demak, eng kichik qiymat 4 va unga faqat $x=7$ da erishiladi.

</details>

**2.** Ikki musbat butun sonning yig‘indisi 23 ga teng. Ularning
ko‘paytmasi eng ko‘pi bilan nechaga teng bo‘ladi? Barcha mos juftliklarni toping.

<details>
<summary>2-mashq uchun ishora</summary>

$(a+b)^2-(a-b)^2=4ab$ tenglikdan foydalaning. Yig‘indi toq bo‘lsa,
ikkala son bir-biriga teng bo‘la oladimi?

</details>

<details>
<summary>2-mashqning yechimi</summary>

Agar $a=b$ bo‘lsa, yig‘indi $2a$ juft bo‘lar edi. Ammo $a+b=23$ toq.
Demak, $a$ va $b$ turli butun sonlar va $|a-b|\ge 1$. Shuning uchun $4ab=23^2-(a-b)^2\le 529-1=528$.
Bundan $ab\le 132$ kelib chiqadi. Tenglik uchun sonlar orasidagi farq
1 bo‘lishi kerak. Yig‘indisi 23 bo‘lgan bunday juftliklar $(11,12)$ va
$(12,11)$. Ikkalasida ham ko‘paytma 132 ga teng.

</details>

**O‘qituvchi uchun savol.** Ikkinchi mashqda butun sonlar o‘rniga musbat haqiqiy sonlar olsak, javob qanday o‘zgaradi?

[Keyingi dars · Sonlar nazariyasi →](02-sonlar-nazariyasi.md)
