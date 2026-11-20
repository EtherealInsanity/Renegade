---
title: Cultivation Realms & Dao Progression Model
type: lore-specification
tags:
  - cultivation
  - realms
  - dao-steps
  - progression
  - account-engine
created: 2026-11-09
---

# Cultivation Realms & Dao Progression Model

The cultivation hierarchy of *Renegade Immortal* is formally structured into a **4-Step, 24-Realm progression ladder** in the novel lore and programmatically encoded into `website/assets/account.js` to map a reader's chapter progress directly to Daoist achievements.

---

## 1. The 4 Universal Cultivation Steps

The novel's cultivation cosmos spans four ascending planes of existence:

```
[4th Step: Heaven Trampling] (Ch. 2061 – 2088+)
  9 Heaven Trampling Bridges ──▶ Heaven Trampling Sovereign
       ▲
[3rd Step: Void & Essences] (Ch. 1661 – 2060)
  Nirvana Void ──▶ Spirit Void ──▶ Arcane Void ──▶ Void Tribulant (9 Trials)
       ▲
[2nd Step: Domain & Nirvana] (Ch. 881 – 1660)
  Nirvana Scryer ──▶ Nirvana Cleanser ──▶ Nirvana Shatterer ──▶ 5 Deva Blights
       ▲
[1st Step: Mortal to Immortal] (Ch. 1 – 880)
  Qi Condensation ──▶ Foundation ──▶ Core ──▶ Nascent Soul ──▶ Soul Formation ──▶ ...
```

---

## 2. Complete Realm Progression Matrix

The progression model (`DAO_STEPS`) defines 24 distinct cultivation realms across 2,088 narrative chapters:

| Step | # | Realm Name | Chinese Name | Chapter Span | Narrative Milestone |
| :---: | :---: | :--- | :--- | :---: | :--- |
| **1st Step** | 1 | Qi Condensation | 凝气期 | 1 – 40 | Absorbing spiritual energy, Heng Yue Sect chore disciple |
| | 2 | Foundation Establishment | 筑基期 | 41 – 90 | Building the spiritual foundation, leaving Zhao |
| | 3 | Core Formation | 结丹期 | 91 – 180 | Gold Dan formation, awakening the Ji Realm slaughter |
| | 4 | Nascent Soul | 元婴期 | 181 – 350 | Nascent Soul manifestation, vengeance upon the Teng clan |
| | 5 | Soul Formation | 化神期 | 351 – 500 | 30 years mortal transformation, Life & Death domain |
| | 6 | Soul Transformation | 婴变期 | 501 – 650 | Origin energy infusion, Suzaku Star ascension |
| | 7 | Ascendant | 问鼎期 | 651 – 800 | Peak of 1st Step, stepping into the Allheaven Star System |
| | 8 | Half-Step Yin-Yang | 半步阴阳 | 801 – 880 | Balancing Corporeal and Illusory origin energy |
| **2nd Step** | 9 | Nirvana Scryer | 窥涅期 | 881 – 1000 | Comprehending origin energy, Thunder Beast capture |
| | 10 | Nirvana Cleanser | 净涅期 | 1001 – 1150 | Origin energy purification, Vermilion Bird Emperor |
| | 11 | Nirvana Shatterer | 碎涅期 | 1151 – 1300 | Shattering origin boundaries, entering Cloud Sea Realm |
| | 12 | 1st Deva Blight: Flesh & Blood | 第一衰：肉身衰 | 1301 – 1380 | Surviving physical flesh decay tribulation |
| | 13 | 2nd Deva Blight: Origin & Bones | 第二衰：元力衰 | 1381 – 1450 | Surviving origin energy decay tribulation |
| | 14 | 3rd Deva Blight: Origin Soul | 第三衰：魂衰 | 1451 – 1520 | Surviving origin soul decay tribulation |
| | 15 | 4th Deva Blight: Dao Heart | 第四衰：道心衰 | 1521 – 1590 | Surviving the collapse and trial of the Dao Heart |
| | 16 | 5th Deva Blight: Life Decline | 第五衰：寿元衰 | 1591 – 1660 | Overcoming the ultimate lifespan tribulation |
| **3rd Step** | 17 | Nirvana Void | 空涅期 | 1661 – 1750 | Entering the 3rd Step, mastering void essences |
| | 18 | Spirit Void | 空灵期 | 1751 – 1840 | Ethereal spirit manifestation in Ancient Tomb |
| | 19 | Arcane Void | 空玄期 | 1841 – 1930 | Great Empyrean power, manifesting the Tenth Sun |
| | 20 | Void Tribulant (9 Trials) | 空劫期 | 1931 – 2020 | Surviving 9 universal trials (Earth, Heaven, Will) |
| | 21 | Half-Step Heaven Trampling | 半步踏天 | 2021 – 2060 | Reaching the foot of the Heaven Trampling Bridges |
| **4th Step** | 22 | 1st – 3rd Heaven Trampling Bridge | 踏天一至三桥 | 2061 – 2070 | Crossing the Corporeal Bridges of Heaven |
| | 23 | 4th – 6th Heaven Trampling Bridge | 踏天四至六桥 | 2071 – 2080 | Crossing the Illusory and Essences Bridges |
| | 24 | 7th – 9th Heaven Trampling Bridge | 踏天七至九桥 | 2081 – 2087 | Crossing the Heavenly Dao Severing Bridges |
| | 25 | Heaven Trampling Sovereign | 踏天境大圆满 | 2088 – 2093 | Transcending the universe: Sovereign Wang Lin |

---

## 3. Account Engine Progression Algorithm (`account.js`)

In `website/assets/account.js` (lines 16–84), the reader profile dashboard dynamically resolves the reader's status:

```javascript
function getCultivationProgress(lastReadCh) {
  for (const step of DAO_STEPS) {
    for (const realm of step.realms) {
      if (lastReadCh >= realm.start && lastReadCh <= realm.end) {
        const realmSpan = realm.end - realm.start + 1;
        const progressInRealm = Math.min(
          100,
          Math.round(((lastReadCh - realm.start + 1) / realmSpan) * 100)
        );
        return {
          stepName: step.name,
          realmName: realm.name,
          progress: progressInRealm,
          totalProgress: Math.min(100, Math.round((lastReadCh / 2088) * 100)),
          currentChapter: lastReadCh
        };
      }
    }
  }
}
```

### UI Presentation
- **Hero Card**: Displays the reader's current realm title, animated progress bar, and active Daoist quotation.
- **Ladder Cards**: Renders three distinct card states:
  1. `Conquered`: Shaded card marked with a completed golden seal.
  2. `Cultivating`: Active card with a pulsing border animation and progress percentage.
  3. `Locked`: Dimmed card waiting for subsequent chapters to be read.
- For complete profile details, see [[Account-Engine]].

---

## 4. Thematic & Markup Symbiosis

The cultivation model is directly tied to the visual presentation across Renegade Reader:
- **Theme Correlates**: Breakthroughs correspond to theme inspirations in [[Themes-and-Styling]]:
  - Qi Condensation to Core Formation $\rightarrow$ `slaughter` (Ji Realm) and `bead` (Heaven Defying Bead).
  - Soul Formation $\rightarrow$ `life-death` (Mortal transformation).
  - Nirvana Scryer $\rightarrow$ `allheaven` and `yellow-springs`.
  - Void Tribulant $\rightarrow$ `astral` (Tenth Sun).
- **Tag Integration**: In-text cultivation status windows and breakthroughs are rendered via `+ ... +` tags as defined in [[Custom-Markup-Tags]].

---

## Navigation
- Return to Novel Structure MOC: [[Novel-Structure-MOC]]
- Canonical Volumes: [[Canonical-Volumes]]
- Metadata Schemas: [[Novel-Metadata-Schemas]]
- Client Account Engine: [[Account-Engine]]
- Thematic Palettes: [[Themes-and-Styling]]
- Custom Xianxia Tags: [[Custom-Markup-Tags]]
- Glossary of Terms: [[Glossary]]
