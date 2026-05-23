(define (domain transport-multimodalny)
  (:requirements :strips :typing :negative-preconditions :action-costs)

  (:types
    lokalizacja obiekt_ruchomy - object
    paczka pojazd - obiekt_ruchomy
    ciezarowka samolot - pojazd
    miasto lotnisko - lokalizacja
  )

  (:predicates
    (w ?obiekt - obiekt_ruchomy ?lok - lokalizacja)
    (zaladowana ?p - paczka ?v - pojazd)
    (polaczenie-drogowe ?l1 - lokalizacja ?l2 - lokalizacja)
    (polaczenie-lotnicze ?a1 - lotnisko ?a2 - lotnisko)
  )

  (:functions
    (total-cost)
    (koszt-drogi ?l1 - lokalizacja ?l2 - lokalizacja)
    (koszt-lotu ?a1 - lotnisko ?a2 - lotnisko)
  )

  (:action zaladuj
    :parameters (?p - paczka ?v - pojazd ?l - lokalizacja)
    :precondition (and 
      (w ?p ?l) 
      (w ?v ?l)
    )
    :effect (and 
      (not (w ?p ?l)) 
      (zaladowana ?p ?v)
      (increase (total-cost) 1)
    )
  )

  (:action rozladuj
    :parameters (?p - paczka ?v - pojazd ?l - lokalizacja)
    :precondition (and 
      (zaladowana ?p ?v) 
      (w ?v ?l)
    )
    :effect (and 
      (not (zaladowana ?p ?v)) 
      (w ?p ?l)
      (increase (total-cost) 1)
    )
  )

  (:action jedz-ciezarowka
    :parameters (?t - ciezarowka ?skad - lokalizacja ?dokad - lokalizacja)
    :precondition (and 
      (w ?t ?skad) 
      (polaczenie-drogowe ?skad ?dokad)
    )
    :effect (and 
      (not (w ?t ?skad)) 
      (w ?t ?dokad)
      (increase (total-cost) (koszt-drogi ?skad ?dokad))
    )
  )

  (:action lec-samolotem
    :parameters (?s - samolot ?skad - lotnisko ?dokad - lotnisko)
    :precondition (and 
      (w ?s ?skad) 
      (polaczenie-lotnicze ?skad ?dokad)
    )
    :effect (and 
      (not (w ?s ?skad)) 
      (w ?s ?dokad)
      (increase (total-cost) (koszt-lotu ?skad ?dokad))
    )
  )
)