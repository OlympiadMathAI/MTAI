[MTAI darslari](README.md)

# 03 · Dirixle prinsipi

Stolda 14 ta karta bor. Ularga 1 dan 14 gacha bo‘lgan sonlar bittadan yozilgan.
Do‘stingiz istalgan 8 ta kartani olib, sizga beradi. Shu kartalar orasidan
yig‘indisi 15 ga teng bo‘lgan ikkita sonni har doim topa olasizmi?

Avval 7 ta karta olib, bunday juftlikdan qochib ko‘ring. Sakkizinchi kartani
ham olsangiz, nima o‘zgaradi?

Yig‘indisi 15 ga teng bo‘lgan har bir juftlikni alohida guruhga joylaymiz.

| 1-guruh | 2-guruh | 3-guruh | 4-guruh | 5-guruh | 6-guruh | 7-guruh |
| --- | --- | --- | --- | --- | --- | --- |
| 1 va 14 | 2 va 13 | 3 va 12 | 4 va 11 | 5 va 10 | 6 va 9 | 7 va 8 |

Har bir karta aynan bitta guruhga kiradi. Bir guruhning ikkala kartasini topish kifoya.

**Isbot.** Faraz qilaylik, olgan kartalaringiz orasida bunday juftlik yo‘q. Unda har bir
guruhdan ko‘pi bilan bittadan karta olgansiz. Jami ko‘pi bilan 7 ta karta
olishingiz mumkin edi. Sizda esa 8 ta karta bor. Demak, biror guruhning ikkala kartasi ham sizda.

**Dirixle prinsipi.** $n+1$ ta buyumni $n$ ta qutiga joylasak, kamida bir qutida ikkita yoki undan ko‘p buyum bo‘ladi.

**Ko‘p uchraydigan xato.** “7 ta karta ham yetadi, masalan, 1 bilan 14 ni
olsak bo‘ldi”, deyish mumkin. Ammo do‘stingiz 1 dan 7 gacha bo‘lgan
kartalarni bersa, ikki sonning yig‘indisi ko‘pi bilan $6+7=13$ bo‘ladi.

## 1-mashq · Yolg‘iz qolgan karta

Endi kartalar 1 dan 15 gacha raqamlangan. Yig‘indisi 16 ga teng juftlik albatta topilishi uchun kamida nechta karta olish kerak?

<details>
<summary>Ishora</summary>

8 ga qaysi sonni qo‘shsangiz, 16 chiqadi? Shu raqamli kartadan nechta bor?

</details>

<details>
<summary>To‘liq yechim</summary>

$(1,15), (2,14), \ldots, (7,9)$ juftliklari yettita guruhni tashkil qiladi.
8 raqamli karta esa o‘zi alohida guruh bo‘ladi.
9 ta karta olsak, kamida bir guruhdan ikkita karta chiqadi. Ularning
yig‘indisi 16 ga teng. 8 ta karta yetmasligi mumkin. Masalan, 1 dan 8 gacha
olsak, eng katta yig‘indi $7+8=15$. Demak, javob **9 ta karta**.

</details>

## 2-mashq · Ketma-ket uchta son

1 dan 24 gacha raqamlangan kartalardan kamida nechtasini olsak, ular orasida albatta uchta ketma-ket son bo‘ladi?

<details>
<summary>Ishora</summary>

Kartalarni $(1,2,3), (4,5,6), \ldots, (22,23,24)$ guruhlariga ajrating.
Har bir guruhdan ko‘pi bilan ikkitadan olsangiz, jami nechta bo‘ladi?

</details>

<details>
<summary>To‘liq yechim</summary>

Sakkizta guruhning har biridan ko‘pi bilan ikkitadan olsak, jami ko‘pi
bilan $8\cdot2=16$ ta karta olamiz. Demak, 17 ta karta olsak, kamida bitta
guruhdagi uchala ketma-ket son ham tanlanadi.

16 ta kartani esa uchta ketma-ket son chiqmaydigan qilib tanlash mumkin.
3 ga karrali sakkizta sonni qoldirib, qolganlarini olamiz. Har qanday uchta ketma-ket
sonning bittasi 3 ga karrali bo‘lgani uchun bunday uchlik to‘liq tanlanmaydi. Javob **17 ta karta**.

</details>

**O‘qituvchi uchun savol.** Nega 2-mashqda har bir guruhdan istalgan ikkita
kartani olish xavfli? Ikki qo‘shni guruhdan uchta ketma-ket son tanlab ko‘ring.

[Keyingi dars · Geometriya →](04-geometriya.md)
