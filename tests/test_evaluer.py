import numpy as np

from pulse.donnees import cle, lire
from pulse.evaluer import rangs, trouves


def test_part_trouvee_calculee_a_la_main():
    negatif = np.array([1, 0, 0, 1, 0, 0, 0, 0, 0, 0])
    note = np.array([9, 8, 1, 7, 0, 0, 0, 0, 0, 0])
    assert trouves(negatif, note, 0.1) == 0.5
    assert trouves(negatif, note, 0.3) == 1


def test_les_rangs_gardent_l_ordre():
    assert rangs(np.array([5.0, -2, 100])).argsort().tolist() == [1, 0, 2]


def test_un_retweet_a_la_meme_cle():
    assert cle("RT @mention My iPad died! #SXSW {link}") == cle("My iPad died #sxsw")


def test_aucun_message_n_est_dans_les_deux_parties():
    d = lire()
    assert not set(d.loc[d["test"], "groupe"]) & set(d.loc[~d["test"], "groupe"])
    assert 0.17 < d["test"].mean() < 0.23
