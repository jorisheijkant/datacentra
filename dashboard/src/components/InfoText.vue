<template>
  <div>
    <h3>Werkwijze</h3>
    <ol>
      <li>
        Per locatie en per jaar (2021 t/m 2025) wordt één satellietbeeld (SuperView of Pléiades)
        opgehaald uit het Satellietdataportaal. De keuze hangt af van bewolking, seizoen en
        kijkhoek.
      </li>
      <li>Alle beelden worden op hetzelfde raster van 0,5 meter per pixel gezet.</li>
      <li>
        Het model vergelijkt twee jaren: elk jaar met het volgende, en het eerste met het laatste
        beschikbare jaar.
      </li>
      <li>
        Pixels met een modelscore van 50% of hoger worden samengevoegd tot vlakken. Vlakken kleiner
        dan 200 m² vallen af.
      </li>
    </ol>

    <h3>Model</h3>
    <p>
      ChangeFormer (versie V6), van Bandara en Patel, “A Transformer-Based Siamese Network for
      Change Detection” (IGARSS 2022).
      <a href="https://github.com/wgcban/ChangeFormer" target="_blank" rel="noopener">Broncode</a>.
    </p>
    <p>
      Het is getraind op
      <a href="https://justchenhao.github.io/LEVIR/" target="_blank" rel="noopener">LEVIR-CD</a>:
      637 beeldparen van Google Earth uit Texas (2002–2018), waarop veranderingen aan gebouwen zijn
      gemarkeerd. Het is niet getraind op Nederland of op datacentra, en wij hebben het niet
      bijgetraind.
    </p>

    <h3>Beperkingen</h3>
    <ul>
      <li>Het model kan bebouwing missen of maar gedeeltelijk omlijnen.</li>
      <li>Verschillen in seizoen, bewolking, licht en kijkhoek kunnen valse detecties geven.</li>
      <li>
        Een detectie betekent niet dat er een datacentrum is gebouwd. Alles binnen het beeld telt
        mee.
      </li>
      <li>De modelscore is geen gemeten kans dat een detectie klopt.</li>
      <li>
        De nauwkeurigheid op deze locaties is niet gemeten. Gebruik de cijfers niet zonder controle.
      </li>
      <li>
        Google Westpoort Groningen ontbreekt, omdat de coördinaten niet bij het datacentrum
        uitkwamen.
      </li>
    </ul>

    <h3>Gebruiksvoorwaarden</h3>
    <p>
      LEVIR-CD mag alleen voor academische doeleinden worden gebruikt. De makers van ChangeFormer
      noemen in hun README alleen niet-commercieel gebruik en onderzoek, terwijl het licentiebestand
      MIT vermeldt.
    </p>
  </div>
</template>

<style scoped>
h3 {
  margin: 1rem 0 0.25rem;
  font-size: 0.85rem;
  text-transform: uppercase;
}

h3:first-child {
  margin-top: 0;
}

p + p {
  margin-top: 0.5rem;
}

ol,
ul {
  margin: 0;
  padding-left: 1.5rem;
}
</style>
