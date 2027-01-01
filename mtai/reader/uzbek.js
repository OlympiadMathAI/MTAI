"use strict";

// Explicit edits for Uzbek prose. Never guess the language of a student's proof.
globalThis.UzbekText = (() => {
  const delimiters = new Map([["$", "$"], ["$$", "$$"], ["\\(", "\\)"], ["\\[", "\\]"]]);

  function afterArguments(text, at) {
    // Also skip bare commands such as \frac{\text{...}}{...}.
    while (text[at] === "{") {
      let depth = 1;
      at++;
      while (at < text.length && depth) {
        if (text[at] === "\\") at++;
        else if (text[at] === "{") depth++;
        else if (text[at] === "}") depth--;
        at++;
      }
    }
    return at;
  }

  function proseOnly(text, edit) {
    const markers = /\$\$?|\\(?:\(|\[)|\\begin\{([\w*]+)\}|\\[a-zA-Z]+\*?|\\./g;
    let start = 0, result = "", marker;
    while ((marker = markers.exec(text))) {
      result += edit(text.slice(start, marker.index));
      const end = marker[1] ? "\\end{" + marker[1] + "}" : delimiters.get(marker[0]);
      if (end) {
        const closing = text.indexOf(end, markers.lastIndex);
        // OCR sometimes drops a closing delimiter. Leave the uncertain tail intact.
        if (closing < 0) return result + text.slice(marker.index);
        markers.lastIndex = closing + end.length;
      } else {
        markers.lastIndex = afterArguments(text, markers.lastIndex);
      }
      result += text.slice(marker.index, markers.lastIndex);
      start = markers.lastIndex;
    }
    return result + edit(text.slice(start));
  }

  function normalize(text) {
    // U+02BB belongs in oʻ/gʻ. Leave point and function primes (O', g'(x)),
    // the mathematical prime U+2032, and glottal stops such as maʼno alone.
    return proseOnly(text, part => part.replace(
      /([oOgG])['\x60‘’ʼ´＇](?=[a-z]|[A-Z]{3}|[A-Z][a-z])|([a-z]g)['\x60‘’ʼ´＇](?![\w(])/g,
      (_, inside, terminal) => (inside || terminal) + "ʻ"
    ));
  }

  // Current Latin spelling: https://gov.uz/en/nurota/pages/yangilangan-alifbo
  const letters = {
    а:"a", б:"b", в:"v", г:"g", д:"d", ё:"yo", ж:"j", з:"z", и:"i", й:"y",
    к:"k", л:"l", м:"m", н:"n", о:"o", п:"p", р:"r", с:"s", т:"t", у:"u",
    ф:"f", х:"x", ч:"ch", ш:"sh", ъ:"ʼ", ь:"", э:"e", ю:"yu", я:"ya",
    ў:"oʻ", қ:"q", ғ:"gʻ", ҳ:"h"
  };

  function latinWord(word) {
    const lower = word.toLowerCase();
    const capitals = word.length > 1 && word === word.toUpperCase();
    let result = "";
    for (let i = 0; i < word.length; i++) {
      const letter = lower[i];
      const afterVowel = i > 0 && "аеёиоуўэюя".includes(lower[i - 1]);
      let latin = letters[letter];
      if (letter === "е") latin = i === 0 || afterVowel ? "ye" : "e";
      if (letter === "ц") latin = afterVowel ? "ts" : "s";
      if (capitals) latin = latin.toUpperCase();
      else if (word[i] !== letter && latin) latin = latin[0].toUpperCase() + latin.slice(1);
      result += latin;
    }
    return result;
  }

  const supported = /^[а-шъьэюяёўқғҳ]$/iu;
  function unfamiliar(text) {
    const letters = new Set();
    proseOnly(text, part => {
      for (const c of part) {
        if (/\p{Script=Cyrillic}/u.test(c) && !supported.test(c)) letters.add(c);
      }
      return "";
    });
    return [...letters];
  }

  function toLatin(text) {
    return proseOnly(text, part => part.replace(/\p{Script=Cyrillic}+/gu, word =>
      // Keep uncertain words intact instead of producing a mixture of scripts.
      [...word].every(c => supported.test(c)) ? latinWord(word) : word
    ));
  }

  return Object.freeze({normalize, toLatin, unfamiliar});
})();
