# Datacentra
Deze code is geschreven als onderdeel van een AI-cursus van het [Fonds Bijzondere Journalistieke Projecten](https://fondsbjp.nl/). 

Deze deelnemer wil de uitbreiding van datacentra monitoren. Hiervoor maken we gebruik van data uit het Satellietdataportaal van de Rijksoverheid en een bestaand AI-model om nieuwe bebouwing te vinden.

## Systeemvereisten
De boel draait op een nieuwere versie van Python, zorg dat je die op je computer hebt staan. Er zijn wat libraries nodig om de code te kunnen draaien, installeer die (bij voorkeur in een _virtual environment_ als `.venv` of `conda`) d.m.v. `scripts/requirements.txt`. Om het dashboard lokaal te kunnen draaien heb je node.js en iets van een package manager nodig. 

Het draaien van de lokale analyse is vrij zwaar. Gebruik bij voorkeur een computer met een goede videokaart en houd rekening met een stevig energieverbruik wanneer je dit loslaat op grote hoeveelheden data.

## Hoe het werkt 
- In `scripts/` staat een uitleg (in het Engels) voor de verschillende stappen die je moet nemen om de beelden te downloaden, het model klaar te zetten en de analyse te draaien. 
- Als je dat hebt gedaan, kun je het dashboard draaien via `npm run dev` (of aanverwant) en daarmee inzicht krijgen in de rsultaten.
- Dit dashboard kun je ook live zetten via iets als [Netlify](netlify.com).

### N.B.
Omdat deze prototypes in een flink tempo moeten worden gemaakt, en dit project technisch vrij ingewikkeld was, heb ik hier meer dan normaal gebruik gemaakt van kunstmatige intelligentie (specifiek Claude Code). De code is niet uitgebreid getest en ook niet bedoeld voor productie. 
