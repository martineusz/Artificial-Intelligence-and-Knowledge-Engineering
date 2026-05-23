(define (problem logistyka-waw-lon)
  (:domain transport-multimodalny)

  (:objects
    waw-centrum lon-centrum - miasto
    waw-lotnisko lon-lotnisko - lotnisko
    ciezarowka-pl ciezarowka-uk - ciezarowka
    boeing737 - samolot
    paczka1 - paczka
  )

  (:init
    (w paczka1 waw-centrum)
    (w ciezarowka-pl waw-centrum)
    (w ciezarowka-uk lon-lotnisko)
    (w boeing737 waw-lotnisko)

    (= (total-cost) 0)

    (polaczenie-drogowe waw-centrum waw-lotnisko)
    (polaczenie-drogowe waw-lotnisko waw-centrum)
    (= (koszt-drogi waw-centrum waw-lotnisko) 50)
    (= (koszt-drogi waw-lotnisko waw-centrum) 50)

    (polaczenie-drogowe lon-lotnisko lon-centrum)
    (polaczenie-drogowe lon-centrum lon-lotnisko)
    (= (koszt-drogi lon-lotnisko lon-centrum) 70)
    (= (koszt-drogi lon-centrum lon-lotnisko) 70)

    (polaczenie-lotnicze waw-lotnisko lon-lotnisko)
    (polaczenie-lotnicze lon-lotnisko waw-lotnisko)
    (= (koszt-lotu waw-lotnisko lon-lotnisko) 500)
    (= (koszt-lotu lon-lotnisko waw-lotnisko) 500)
  )

  (:goal
    (and
      (w paczka1 lon-centrum)
    )
  )

  (:metric minimize (total-cost))
)