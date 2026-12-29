# Arabic on screen
- Always through the engines (PIL + libraqm, `direction='rtl', language='ar'`); never letter-by-letter, never reversed by hand, no tashkeel unless needed.
- Fonts: Cairo (Black/Bold/Regular), Tajawal, Noto Kufi Arabic ExtraBold (pixel).
- **Numbers with Arabic units:** two separate words, number on the RIGHT («7,500 لتر»). In captions this is automatic (word layout); for big numbers use `big_number(..., suffix=" لتر")`.
- Dialect: default Levantine (أردني/شامي) for social, simple and warm; فصحى مبسطة when asked or for formal series.
- Mandatory check before every full render: an Arabic test sheet / stills of every caption (spelling, joining, dots, hamza, taa marbuta, word order).

## Religious & cultural sensitivity (all styles, non-negotiable)
- Never depict prophets, the Sahaba or Ahl al-Bayt: no faces, figures, silhouettes with features, or AI renders. Show them through calligraphy of the name, light, architecture or maps.
- Qur'an verses: only exact text from a reliable mushaf source. Never generate or paraphrase them as if they were verses. No background music under recitation.
- Ramadan and Eid content: warm and respectful. No jokes about worship.
- No sectarian, ethnic or national mockery. Contested history (wars, borders): present it as sourced facts with several perspectives, not slogans.
