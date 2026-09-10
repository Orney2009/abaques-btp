import django.dispatch

# Émis après un calcul réussi (CalculerView) — kwargs : abaque, utilisateur
# (None si anonyme). calcul ignore qui écoute : c'est historique qui s'y
# abonne (DTS/architecture : Historique dépend de Moteur de calcul, jamais
# l'inverse — cf. calcul/admin.py pour la même contrainte côté catalogue).
calcul_effectue = django.dispatch.Signal()
