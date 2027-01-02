# Where the methods differ on the test

Written by `schemesearch/analysis.py` from `test.json`. What stands here was fixed before the test ([log entry 35](../docs/decisions.md)).

**No claim is made from this file.** The groups are small, and there are many of them. So some will look interesting by chance. The only claims are the three in the README.

## By language and by source

In brackets: the 95% range. In the last two rows the collection holds only the documents of that source, and only the questions count that have a right document there.

**MRR@10**

| Group | Questions | Title-only search | BM25 | Meaning search | Hybrid search |
|---|---|---|---|---|---|
| All questions | 70 | 0.021 (0.004 to 0.044) | 0.472 (0.367 to 0.579) | 0.547 (0.445 to 0.646) | 0.553 (0.450 to 0.657) |
| English | 47 | 0.024 (0.000 to 0.057) | 0.537 (0.413 to 0.662) | 0.659 (0.544 to 0.770) | 0.641 (0.524 to 0.754) |
| Hinglish | 23 | 0.014 (0.000 to 0.037) | 0.340 (0.166 to 0.529) | 0.317 (0.165 to 0.486) | 0.375 (0.190 to 0.572) |
| Only Wikipedia's documents | 56 | 0.032 (0.007 to 0.063) | 0.455 (0.347 to 0.566) | 0.504 (0.395 to 0.615) | 0.533 (0.419 to 0.646) |
| Only official pages | 14 | 0.000 (0.000 to 0.000) | 0.744 (0.552 to 0.917) | 0.907 (0.771 to 1.000) | 0.907 (0.771 to 1.000) |

**In the first 5 (Recall@5)**

| Group | Questions | Title-only search | BM25 | Meaning search | Hybrid search |
|---|---|---|---|---|---|
| All questions | 70 | 0.057 (0.014 to 0.115) | 0.585 (0.471 to 0.700) | 0.671 (0.557 to 0.772) | 0.685 (0.571 to 0.786) |
| English | 47 | 0.063 (0.000 to 0.149) | 0.680 (0.553 to 0.809) | 0.787 (0.659 to 0.894) | 0.808 (0.680 to 0.915) |
| Hinglish | 23 | 0.043 (0.000 to 0.131) | 0.391 (0.217 to 0.609) | 0.434 (0.260 to 0.653) | 0.434 (0.217 to 0.653) |
| Only Wikipedia's documents | 56 | 0.071 (0.017 to 0.143) | 0.625 (0.500 to 0.750) | 0.678 (0.553 to 0.804) | 0.696 (0.571 to 0.822) |
| Only official pages | 14 | 0.000 (0.000 to 0.000) | 0.857 (0.642 to 1.000) | 1.000 (1.000 to 1.000) | 1.000 (1.000 to 1.000) |

## Missed by every method

11 of 70 questions: no search has a right document in the top 10.

- **41** (English): "I am 19, from a poor village family, and left studies after 10th. Is there free job training that also finds me a job afterwards?" Right scheme: *Deen Dayal Upadhyaya Grameen Kaushalya Yojana*.
- **42** (Hinglish): "Hamari basti ki garib mahilaye bachat samuh bana ke chhota loan lena chahti hain kaam shuru karne ko. Shehar aur gaon dono ke garibo ke liye aisi kaunsi madad hai?" Right scheme: *Deen Dayal Upadhyaya Antyodaya Yojana*.
- **45** (Hinglish): "Meri beti ne 5vi ke baad school chhod diya. Hum garib ST parivar hain aur school door hai. Ladkiyo ke liye free hostel wala school hai kya?" Right scheme: *Kasturba Gandhi Balika Vidyalaya*.
- **51** (Hinglish): "Papa ke paas 2 acre zameen hai. Suna hai kisano ko saal me 3 baar 2000 rupay bank me aate hain, kaise milega?" Right scheme: *Pradhan Mantri Kisan Samman Nidhi*.
- **57** (Hinglish): "Hum gaon ke sabse garib me se hain, zameen nahi, kai baar khana nahi hota. Mahine ka 35 kilo anaj 2-3 rupay kilo me mil sakta hai kya?" Right scheme: *Antyodaya Anna Yojana*.
- **66** (Hinglish): "Hamare kuch gaon milke shehar jaisi suvidha pa sakte hain kya, jaise paani, naali, street light, jo private company panchayat ke saath banaye, taki log shehar na bhage?" Right scheme: *Providing Urban Amenities to Rural Areas*.
- **72** (Hinglish): "Gaon ke paas sabse pehla sarkari dawakhana kaunsa hota hai jahan ek doctor baithta hai aur chhoti bimari, delivery aur teeke ka kaam hota hai?" Right scheme: *Primary Health Centre (India)*.
- **78** (Hinglish): "Meri chhoti factory hai, payment aur bank ki dikkat atki padi hai. Kendra ka koi portal hai kya jahan chhote udyog shikayat karte hain aur madad milti hai?" Right scheme: *MSME-Champions*.
- **84** (Hinglish): "Main kisan hu, pata nahi khet me kitni khaad dalni chahiye. Sarkar mitti ki jaanch karke report aur salah deti hai kya?" Right scheme: *Soil Health Card Scheme*.
- **90** (Hinglish): "Sarkar ka poore desh ke ilaj aur aspatal ke liye bada lakshya kya hai, jaise 2017 me GDP ka 2.5% sehat pe kharch karne ki baat?" Right scheme: *National Health Policy*.
- **93** (Hinglish): "Gaon ki woh didi kaun hoti hai jo ghar ghar jaake pregnant aurato ko hospital le jati hai aur baccho ke teeke ka dhyan rakhti hai? Main 8vi pass hu, main ban sakti hu kya?" Right scheme: *Accredited Social Health Activist*.

## Found by one method and not by the other, in the top 5

### Meaning search and BM25

| Both | Only Meaning search | Only BM25 | None of the two |
|---|---|---|---|
| 34 | 13 | 7 | 16 |

Only Meaning search:

- **33** (Hinglish): "Hamara adivasi gaon MP me hai, hospital bahut door hai. Doctor aur dawai wali gaadi gaon me aati hai kya?" Right scheme: *Deen Dayal Mobile Health Clinic*. Meaning search: place 3. BM25: not in the top 10.
- **34** (English): "My professor is above 45 and has spent his whole life on research as a statistician. Is there a government honour he can be nominated for?" Right scheme: *Sukhatme National Award in Statistics*. Meaning search: place 1. BM25: not in the top 10.
- **35** (English): "My baby was born last week. Where can she get all the injections a child needs in the first years, without paying?" Right scheme: *Universal Immunisation Programme*. Meaning search: place 5. BM25: not in the top 10.
- **36** (Hinglish): "Main sarkari school ka principal hu. Kendra purane school ko nayi shiksha niti ke hisab se model school bana raha hai kya, hamara kaise chuna jayega?" Right scheme: *Pradhan Mantri Schools for Rising India*. Meaning search: place 3. BM25: not in the top 10.
- **40** (English): "Our state university and its colleges have poor labs and buildings. Does the centre give money to states to improve colleges?" Right scheme: *Rashtriya Uchchatar Shiksha Abhiyan*. Meaning search: place 2. BM25: not in the top 10.
- **43** (English): "I use a wheelchair and cannot get into government offices or onto buses. Is the government doing anything to add ramps and lifts?" Right scheme: *Accessible India Campaign*. Meaning search: place 2. BM25: not in the top 10.
- **48** (Hinglish): "Main 20 saal ka student hu, samaj seva aur leadership seekhna chahta hu. Koi sarkari portal hai kya jahan naujawan iske liye register karte hain?" Right scheme: *Mera Yuva Bharat*. Meaning search: place 1. BM25: not in the top 10.
- **49** (English): "I have chewed gutka for ten years and want to stop. Is there a government place that gives counselling and medicine to quit?" Right scheme: *Tobacco cessation clinics in India*. Meaning search: place 1. BM25: not in the top 10.
- **56** (English): "I am a poor woman in Kerala. Can I join a neighbourhood women's group to save money, take a small loan and start something like a canteen?" Right scheme: *Kudumbashree*. Meaning search: place 1. BM25: not in the top 10.
- **71** (English): "I am pregnant with my first baby and had to stop working. Do I get Rs 5000 from the centre in instalments?" Right scheme: *Pradhan Mantri Matri Vandana Yojana*. Meaning search: place 1. BM25: not in the top 10.
- **82** (English): "I work in a factory on less than Rs 21,000 a month and money is cut from my pay for cover. What treatment and sick pay do I get?" Right scheme: *Employees' State Insurance Corporation*. Meaning search: place 2. BM25: not in the top 10.
- **89** (English): "Every month 12% of my salary is cut for retirement and my company adds the same. How do I check the balance and take it out when I change jobs?" Right scheme: *Employees' Provident Fund Organisation*. Meaning search: place 3. BM25: not in the top 10.
- **95** (English): "I am a 19 year old Dalit boy in Gujarat and very shy in front of people. Is there a free week-long government shibir in my district where young people like me build confidence and learn yoga?" Right scheme: *Personality Development and Yogasan Training Camp for Schedule Caste*. Meaning search: place 1. BM25: place 10.

Only BM25:

- **37** (English): "My father retired from the Army. Where can he and my mother get treatment now without paying hospital bills?" Right scheme: *Ex-servicemen Contributory Health Scheme*. Meaning search: place 8. BM25: place 3.
- **47** (English): "We live in a mud house and have never owned a pucca one. Does the centre give money or cheaper loan interest to build a first house?" Right scheme: *Pradhan Mantri Awas Yojana*. Meaning search: not in the top 10. BM25: place 1.
- **54** (Hinglish): "Meri chhoti chai ki dukan hai aur aam bank mujhe loan nahi dete. Kendra ne 2015 me chhote dukandaro ko finance company ke through karz dilane ke liye kaunsi sanstha banayi thi?" Right scheme: *Micro Units Development and Refinance Agency Bank*. Meaning search: place 7. BM25: place 3.
- **75** (Hinglish): "Maharashtra me hamare gaon me har saal sukha padta hai. State naale gehre karke aur khet talab bana ke gaon ko paani me atmanirbhar bana rahi hai kya?" Right scheme: *Jalyukt Shivar Abhiyan*. Meaning search: not in the top 10. BM25: place 1.
- **85** (English): "Groundwater in our district keeps falling. Is there a central drive, started in 2019, for rainwater harvesting and reviving ponds in water-short districts?" Right scheme: *Jal Shakti Abhiyan*. Meaning search: place 6. BM25: place 1.
- **94** (English): "We live in Cuttack and stopped at two children after my wife's operation. I heard such couples get a special pass from the state that gives them benefits. How do we get it?" Right scheme: *Green card scheme in Odisha*. Meaning search: not in the top 10. BM25: place 4.
- **98** (English): "I have pale patches on my skin with no feeling in them, and the doctor says it is leprosy. Are the medicines free at a government hospital?" Right scheme: *National Leprosy Eradication Program*. Meaning search: place 9. BM25: place 4.

### Hybrid search and BM25

| Both | Only Hybrid search | Only BM25 | None of the two |
|---|---|---|---|
| 38 | 10 | 3 | 19 |

Only Hybrid search:

- **33** (Hinglish): "Hamara adivasi gaon MP me hai, hospital bahut door hai. Doctor aur dawai wali gaadi gaon me aati hai kya?" Right scheme: *Deen Dayal Mobile Health Clinic*. Hybrid search: place 4. BM25: not in the top 10.
- **34** (English): "My professor is above 45 and has spent his whole life on research as a statistician. Is there a government honour he can be nominated for?" Right scheme: *Sukhatme National Award in Statistics*. Hybrid search: place 4. BM25: not in the top 10.
- **40** (English): "Our state university and its colleges have poor labs and buildings. Does the centre give money to states to improve colleges?" Right scheme: *Rashtriya Uchchatar Shiksha Abhiyan*. Hybrid search: place 4. BM25: not in the top 10.
- **44** (English): "We have two children and do not want more. Where can my wife or I get a free operation or pills from the government to stop having babies?" Right scheme: *Family planning in India*. Hybrid search: place 2. BM25: not in the top 10.
- **52** (English): "Health workers came to our door to give two drops in the mouth to my child, who is under five. What is it, and do we pay?" Right scheme: *Pulse Polio*. Hybrid search: place 2. BM25: place 6.
- **56** (English): "I am a poor woman in Kerala. Can I join a neighbourhood women's group to save money, take a small loan and start something like a canteen?" Right scheme: *Kudumbashree*. Hybrid search: place 5. BM25: not in the top 10.
- **71** (English): "I am pregnant with my first baby and had to stop working. Do I get Rs 5000 from the centre in instalments?" Right scheme: *Pradhan Mantri Matri Vandana Yojana*. Hybrid search: place 5. BM25: not in the top 10.
- **82** (English): "I work in a factory on less than Rs 21,000 a month and money is cut from my pay for cover. What treatment and sick pay do I get?" Right scheme: *Employees' State Insurance Corporation*. Hybrid search: place 4. BM25: not in the top 10.
- **87** (Hinglish): "Hamare state ki bijli baantne wali company karz me doobi hai. Kendra ki koi scheme hai kya jisme state uska zyadatar karz apne upar le leti hai?" Right scheme: *Ujjwal DISCOM Assurance Yojana*. Hybrid search: place 4. BM25: not in the top 10.
- **95** (English): "I am a 19 year old Dalit boy in Gujarat and very shy in front of people. Is there a free week-long government shibir in my district where young people like me build confidence and learn yoga?" Right scheme: *Personality Development and Yogasan Training Camp for Schedule Caste*. Hybrid search: place 1. BM25: place 10.

Only BM25:

- **47** (English): "We live in a mud house and have never owned a pucca one. Does the centre give money or cheaper loan interest to build a first house?" Right scheme: *Pradhan Mantri Awas Yojana*. Hybrid search: place 7. BM25: place 1.
- **75** (Hinglish): "Maharashtra me hamare gaon me har saal sukha padta hai. State naale gehre karke aur khet talab bana ke gaon ko paani me atmanirbhar bana rahi hai kya?" Right scheme: *Jalyukt Shivar Abhiyan*. Hybrid search: not in the top 10. BM25: place 1.
- **94** (English): "We live in Cuttack and stopped at two children after my wife's operation. I heard such couples get a special pass from the state that gives them benefits. How do we get it?" Right scheme: *Green card scheme in Odisha*. Hybrid search: not in the top 10. BM25: place 4.

### Hybrid search and Meaning search

| Both | Only Hybrid search | Only Meaning search | None of the two |
|---|---|---|---|
| 41 | 7 | 6 | 16 |

Only Hybrid search:

- **37** (English): "My father retired from the Army. Where can he and my mother get treatment now without paying hospital bills?" Right scheme: *Ex-servicemen Contributory Health Scheme*. Hybrid search: place 3. Meaning search: place 8.
- **44** (English): "We have two children and do not want more. Where can my wife or I get a free operation or pills from the government to stop having babies?" Right scheme: *Family planning in India*. Hybrid search: place 2. Meaning search: place 6.
- **52** (English): "Health workers came to our door to give two drops in the mouth to my child, who is under five. What is it, and do we pay?" Right scheme: *Pulse Polio*. Hybrid search: place 2. Meaning search: place 10.
- **54** (Hinglish): "Meri chhoti chai ki dukan hai aur aam bank mujhe loan nahi dete. Kendra ne 2015 me chhote dukandaro ko finance company ke through karz dilane ke liye kaunsi sanstha banayi thi?" Right scheme: *Micro Units Development and Refinance Agency Bank*. Hybrid search: place 1. Meaning search: place 7.
- **85** (English): "Groundwater in our district keeps falling. Is there a central drive, started in 2019, for rainwater harvesting and reviving ponds in water-short districts?" Right scheme: *Jal Shakti Abhiyan*. Hybrid search: place 4. Meaning search: place 6.
- **87** (Hinglish): "Hamare state ki bijli baantne wali company karz me doobi hai. Kendra ki koi scheme hai kya jisme state uska zyadatar karz apne upar le leti hai?" Right scheme: *Ujjwal DISCOM Assurance Yojana*. Hybrid search: place 4. Meaning search: place 6.
- **98** (English): "I have pale patches on my skin with no feeling in them, and the doctor says it is leprosy. Are the medicines free at a government hospital?" Right scheme: *National Leprosy Eradication Program*. Hybrid search: place 2. Meaning search: place 9.

Only Meaning search:

- **35** (English): "My baby was born last week. Where can she get all the injections a child needs in the first years, without paying?" Right scheme: *Universal Immunisation Programme*. Hybrid search: not in the top 10. Meaning search: place 5.
- **36** (Hinglish): "Main sarkari school ka principal hu. Kendra purane school ko nayi shiksha niti ke hisab se model school bana raha hai kya, hamara kaise chuna jayega?" Right scheme: *Pradhan Mantri Schools for Rising India*. Hybrid search: not in the top 10. Meaning search: place 3.
- **43** (English): "I use a wheelchair and cannot get into government offices or onto buses. Is the government doing anything to add ramps and lifts?" Right scheme: *Accessible India Campaign*. Hybrid search: not in the top 10. Meaning search: place 2.
- **48** (Hinglish): "Main 20 saal ka student hu, samaj seva aur leadership seekhna chahta hu. Koi sarkari portal hai kya jahan naujawan iske liye register karte hain?" Right scheme: *Mera Yuva Bharat*. Hybrid search: place 7. Meaning search: place 1.
- **49** (English): "I have chewed gutka for ten years and want to stop. Is there a government place that gives counselling and medicine to quit?" Right scheme: *Tobacco cessation clinics in India*. Hybrid search: not in the top 10. Meaning search: place 1.
- **89** (English): "Every month 12% of my salary is cut for retirement and my company adds the same. How do I check the balance and take it out when I change jobs?" Right scheme: *Employees' Provident Fund Organisation*. Hybrid search: place 7. Meaning search: place 3.
