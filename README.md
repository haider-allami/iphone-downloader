# iphone-downloader

Downloadt video of audio van YouTube, TikTok en Instagram op een iPhone. Alles draait op de iPhone zelf: a-Shell voert `dl.py` uit en `dl.py` gebruikt yt-dlp. Er is geen server.

Alleen voor je eigen video's of video's waarvoor je toestemming hebt. YouTube staat downloaden buiten de app niet toe in zijn voorwaarden.

## 1. Installeren in a-Shell

Installeer **a-Shell** uit de App Store en open de app. Vervang `GEBRUIKER` door je GitHub-naam. De repo moet openbaar zijn.

```
cd ~/Documents
curl -L -O https://raw.githubusercontent.com/GEBRUIKER/iphone-downloader/main/dl.py
curl -L -O https://raw.githubusercontent.com/GEBRUIKER/iphone-downloader/main/requirements.txt
pip install --require-hashes --only-binary :all: --no-deps -r requirements.txt
```

## 2. Opdracht "Downloader klaar"

Maak eerst deze. De naam moet exact kloppen.

1. **Als** `Opdrachtinvoer` **begint met** `FOUT`
2. **Toon melding**: `Opdrachtinvoer`
3. **Anders**
4. a-Shell **Get File**: `Opdrachtinvoer`
5. **Deel**: het bestand uit stap 4
6. **Einde als**

## 3. Opdracht "Downloader"

Zet bij de details **Toon in deelblad** aan en laat alleen **URL's** en **Tekst** toe. Geen invoer? Kies **Haal klembord op**.

1. **Haal URL's op uit** `Opdrachtinvoer`
2. **Haal onderdeel op uit lijst**: eerste onderdeel
3. **Kies uit menu**: `Video` en `Audio`
4. Zet onder `Video` een **Tekst** met `video` en onder `Audio` een **Tekst** met `audio`
5. **Codeer met base64**: het onderdeel uit stap 2, met **Regeleinden: Geen**
6. a-Shell **Execute Command**, met **Open Window: open**:

```
cd ~/Documents
python3 dl.py [Menuresultaat] [Base64-gecodeerd]
```

`[Menuresultaat]` en `[Base64-gecodeerd]` zijn variabelen die je invoegt, geen tekst die je typt.

## 4. Gebruiken

Tik in YouTube, TikTok of Instagram op **Deel** en kies **Downloader**. Na afloop opent het deelmenu en kies je **Bewaar video** of **Bewaar in Bestanden**.

Een tweede iPhone? Deel beide opdrachten via een iCloud-link en doe daar stap 1.

## Updaten

Werkt YouTube niet meer, dan is er meestal een nieuwe yt-dlp nodig. Doe dit op je computer:

```
uv pip compile requirements.in --generate-hashes --upgrade --no-header --no-annotate -o requirements.txt
```

Test het, push het en voer stap 1 opnieuw uit op de iPhone.

## Veiligheid

- Alleen https-links van YouTube, TikTok en Instagram worden aanvaard.
- De link gaat als base64 naar a-Shell, zodat een link nooit als commando kan worden uitgevoerd.
- De vier pakketten staan vast op versie en hash. Is een pakket aangepast, dan stopt de installatie.
- Er wordt nergens ingelogd en er worden geen cookies van Safari gelezen.
- Wie in deze repo kan pushen, bepaalt wat er bij de volgende installatie op de iPhone komt. Zet dus tweestapsverificatie aan op GitHub.

## Beperkingen

- Instagram vraagt vaak een login. Die video's werken niet.
- Privévideo's werken niet.
- Per link wordt één video gedownload, maximaal rond 1080p.

## Tests

```
python3 -m unittest
```
