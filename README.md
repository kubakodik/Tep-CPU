Tep CPU

Tep CPU — první veřejný release

Lehký Linux overlay indikátor aktivity CPU ve formě animovaného srdce.

Aplikace je navržená hlavně pro:

- Linux desktop prostředí,
- autostart,
- spodní lištu nebo volný roh obrazovky,
- dlouhodobý běh na pozadí.

---

Základní instalace

1. Rozbalte složku Tep_CPU kamkoliv.

2. Upravte cesty v Tep_CPU.desktop podle skutečného umístění složky.

Zkontrolujte hlavně řádky:

Exec=
Path=
Icon=

Příklad:

Exec=python3 /home/user/Tep_CPU/Tep_pc.py

Path=/home/user/Tep_CPU

Icon=/home/user/Tep_CPU/icon.png

3. Přetáhněte Tep_CPU.desktop na plochu.

Důležité:
Desktop launcher doporučuji ponechat na ploše i při používání autostartu.

Launcher slouží také pro:

- reset pozice overlaye,
- rychlé opětovné spuštění,
- snadnější přetažení overlaye po restartu.

4. Volitelně přidejte Tep_CPU.desktop do autostartu desktop prostředí Linuxu.

5. Pokud Linux zobrazí launcher jako text:

- označte soubor jako důvěryhodný,
- nebo povolte spouštění souboru jako programu.

---

Závislosti

Potřebné:

- Python 3
- tkinter
- pip

Volitelné:

- psutil

Pokud psutil není dostupný:

- aplikace automaticky použije Linux /proc/stat.

Volitelná instalace rozšířeného měření CPU:

pip install -r requirements.txt

---

Soubory projektu

- Tep_pc.py
  hlavní Tkinter overlay aplikace

- Tep_CPU.desktop
  Linux launcher

- icon.png
  ikona aplikace

- requirements.txt
  seznam volitelných Python knihoven

- README.md
  hlavní dokumentace projektu

- FIRST_START.txt
  rychlý návod pro první spuštění

- LICENSE
  licence projektu

---

Chování aplikace

- První spuštění otevře overlay.
- Další spuštění nevytvoří druhé okno.
- Další spuštění resetuje pozici běžící instance.

Pozice overlaye se ukládá do:

~/.config/tep_cpu/config.json

---

Doporučení pro používání

Doporučené umístění:

- spodní lišta,
- nebo volný roh obrazovky.

Po restartu aplikace:

- overlay krátce lépe reaguje na zachycení myší,
- doporučuji případné přetažení provést hned po restartu.

Při dlouhém běhu může Linux hůře rozlišovat:

- overlay okno,
- a objekty pod ním.

Pokud se overlay dostane mimo obraz nebo nejde pohodlně přetáhnout:

- spusťte Tep_CPU.desktop znovu z plochy,
- tím dojde k automatickému resetu pozice.

---

Autostart

Autostart se v této verzi nenastavuje automaticky.

Použijte:

- Tep_CPU.desktop
- a nastavení vašeho Linux desktop prostředí.

I při používání autostartu doporučuji ponechat launcher na ploše kvůli:

- resetu pozice,
- rychlému restartu,
- a snadnější manipulaci s overlayem.
