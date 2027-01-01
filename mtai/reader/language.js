"use strict";

// The reader uses the same multilingual OCR model for both interfaces.
// Language changes are local to this tab. Never translate the student's work.
const ReaderLanguage = (() => {
  const phrases = {
    moveBlock:["Move block", "Joyini oʻzgartirish"],
    resizeBlock:["Resize block", "Oʻlchamini oʻzgartirish"],
    figure:["Figure from the original", "Asl nusxadagi chizma"],
    placed:["Drag the figure to move it. Resize with the lower right corner. Check that all labels are visible.",
            "Chizmani surib joyini, pastki oʻng burchagidan tortib oʻlchamini oʻzgartiring. Belgilarni tekshiring."],
    deleted:["Block removed. Undo restores it.", "Qism oʻchirildi. Qaytarish tugmasi uni tiklaydi."],
    saved:["Save creates a read-only HTML file with the figures. Keep this tab open to continue editing.",
           "HTML fayl chizmalar bilan birga saqlanadi. Tahrirlash uchun bu sahifani ochiq qoldiring."],
    saveFailed:["Could not save this page. Keep the tab open and try again.",
                "Yechim saqlanmadi. Sahifani yopmay, qayta urinib koʻring."],
    onlyText:["Copied text only. Choose Save to keep the figures too.",
              "Faqat matn nusxalandi. Chizmalarni saqlash uchun Saqlash tugmasini bosing."],
    title:["Handwriting reader · MTAI", "Qoʻlyozmani oʻqish · MTAI"],
    check:["Compare signs, exponents and subscripts with the original before copying.",
           "Nusxalashdan oldin oʻ, gʻ, ishoralar, darajalar va indekslarni asl nusxa bilan solishtiring."],
    tip:["Select a few lines to read, or use Place figure to keep a diagram or grid.",
         "Matnni belgilang yoki chizma va jadval uchun Chizma qoʻshish tugmasini bosing."],
    removed:["File removed. The solution stays on your paper.", "Fayl olib tashlandi. Yechimingiz saqlanib qoldi."],
    example:["Choose Read image. The first scan loads the model.", "Oʻqish tugmasini bosing. Dastlab model yuklanadi."],
    upload:["Choose a JPEG or PNG up to 10 MiB, or a PDF up to 32 MiB.",
            "10 MiB gacha JPEG yoki PNG, yoki 32 MiB gacha PDF tanlang."],
    imageSize:["Choose an image up to 24 megapixels with each side at least 20 pixels.",
               "Rasm 24 megapikseldan oshmasin. Har bir tomoni kamida 20 piksel boʻlsin."],
    badImage:["This image could not be opened. Try another JPEG or PNG.",
              "Rasm ochilmadi. Boshqa JPEG yoki PNG tanlang."],
    camera:["Camera unavailable. Allow camera access or choose a file.",
            "Kamera ishlamayapti. Kameraga ruxsat bering yoki fayl tanlang."],
    opening:["Opening this PDF on your computer…", "PDF shu qurilmada ochilmoqda…"],
    pdfSize:["Choose a PDF with 1–1,000 pages and a file size up to 32 MiB.",
             "1 dan 1 000 sahifagacha boʻlgan, hajmi 32 MiB dan oshmaydigan PDF tanlang."],
    pageSize:["This page is too narrow to read. Try an image of the relevant lines.",
              "Bu sahifa juda tor. Kerakli qatorlarning rasmini tanlang."],
    pdfLocked:["This PDF needs a password. Choose an unlocked copy.",
               "Bu PDF parol bilan himoyalangan. Parolsiz nusxasini tanlang."],
    pdfSetup:["The local PDF reader is unavailable. Run the reader setup and reload.",
              "PDF oʻquvchi topilmadi. Oʻrnatish buyrugʻini qayta bajaring va sahifani yangilang."],
    badPDF:["Could not open this PDF page. Try another file or a photo of the page.",
            "PDF sahifasi ochilmadi. Boshqa fayl yoki sahifa rasmini tanlang."],
    pageReady:["Select a few lines to scan, or use the whole page’s embedded text.",
               "Oʻqish uchun qatorlarni belgilang yoki sahifadagi tayyor matnni oling."],
    imported:["Added the whole page’s PDF text. Check line order, symbols and fractions.",
              "Butun sahifadagi matn qoʻshildi. Qatorlar tartibini, belgilarni va kasrlarni tekshiring."],
    lost:["The local reader did not respond. Check the terminal and try again.",
          "Dasturdan javob kelmadi. Terminalni tekshiring va qayta urinib koʻring."],
    truncated:["The last line may be cut off. Undo and read a smaller area.",
               "Oxirgi qator toʻliq boʻlmasligi mumkin. Amalni qaytaring va kichikroq qismni belgilang."],
    undo:["Last change undone.", "Oxirgi amal bekor qilindi."],
    selected:["Clipboard unavailable. Select text by hand or save the page.", "Matnni qoʻlda belgilang yoki sahifani saqlang."],
    cleared:["Paper cleared.", "Yechim tozalandi."],
    copy:["Copy", "Nusxalash"], copied:["Copied", "Nusxalandi"],
    preview:["Preview", "Koʻrish"], edit:["Edit", "Tahrir"],
    scanning:["Reading…", "Oʻqilmoqda…"], append:["Add scan", "Qoʻshish"], read:["Read image", "Oʻqish"],
    steady:["Use even light and hold still.", "Yorugʻlik bir tekis tushsin. Kamerani qimirlatmang."],
    cropped:["Selected area", "Belgilangan qism"], select:["Drag to select a few lines", "Qatorlarni belgilang"],
    time:["Reading locally", "Shu qurilmada oʻqilmoqda"],
    first:["The first scan loads the model.", "Birinchi marta model yuklanadi."],
    long:["Long passages can take several minutes.", "Uzun matn bir necha daqiqa vaqt olishi mumkin."],
    adjusted:["Check the edited words against the original. Undo restores the previous text.",
              "Tuzatilgan soʻzlarni asl nusxa bilan solishtiring. Qaytarish tugmasi avvalgi matnni tiklaydi."],
    unchanged:["No applicable letters found outside formulas.", "Formulalardan tashqarida mos harf topilmadi."],
  };

  const select = document.getElementById("language");
  const isUzbek = () => select.value === "uz";
  const label = key => phrases[key][isUzbek() ? 1 : 0];
  const translations = [];
  for (const [suffix, property] of [["", "textContent"], ["-title", "title"],
                                    ["-label", "ariaLabel"], ["-placeholder", "placeholder"]]) {
    const attr = "data-uz" + suffix;
    for (const el of document.querySelectorAll("[" + attr + "]")) {
      translations.push({el, property, en:el[property], uz:el.getAttribute(attr)});
    }
  }

  function apply() {
    document.documentElement.lang = select.value;
    document.title = label("title");
    for (const {el, property, en, uz} of translations) el[property] = isUzbek() ? uz : en;
  }

  function apiError(code, fallback) {
    if (!isUzbek()) return fallback;
    return ({
      409:"Boshqa rasm oʻqilmoqda. Tugashini kuting.",
      413:"Rasm juda katta. Kichikroq qismni belgilang.",
      422:"Matnni oʻqib boʻlmadi. Bir necha qatorni aniqroq belgilang.",
      503:"Modelni yuklab boʻlmadi. Dastur oʻrnatilganini tekshiring.",
    })[code] || "Rasm oʻqilmadi. Kichikroq qismni belgilang yoki dasturni qayta ishga tushiring.";
  }
  return {isUzbek, label, apply, apiError};
})();
