import pytest
import pandas as pd
from unittest.mock import Mock, patch, MagicMock
import sys
import os

# Importa direttamente le classi dal file actions.py
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

# Crea un mock per il dataframe prima di importare actions
mock_df = pd.DataFrame({
    'id_controllo_ufficiale': [1437324, 1437445, 1437674, 1437793, 999999],
    'comune': ['TORRE LE NOCELLE', 'AVELLINO', 'AVELLINO', 'FLUMERI', 'TEST_COMUNE'],
    'provincia_stab': ['Avellino', 'Avellino', 'Avellino', 'Avellino', 'Test'],
    'oggetto_non_conformita': [
        "TRACCIABILITA' E RINTRACCIABILITA' ALIMENTI",
        "TRACCIABILITA' E RINTRACCIABILITA' ALIMENTI",
        'ETICHETTATURA ALIMENTI',
        'ALTRO:-documentazione-------',
        'TEST_NC'
    ],
    'anno_controllo': [2020, 2020, 2020, 2020, 2021]
})

# Patch il pandas.read_csv prima di importare il modulo
with patch('pandas.read_csv', return_value=mock_df):
    exec(open('actions.py').read())

# Ora importa le classi dal namespace globale
ActionLookupComune = globals()['ActionLookupComune']
ActionLookupProvincia = globals()['ActionLookupProvincia']
ActionLookupNC = globals()['ActionLookupNC']
ActionLookupAnno = globals()['ActionLookupAnno']


class TestActions:
    """Test suite completa per tutte le operazioni in actions.py"""

    @pytest.fixture
    def mock_tracker(self):
        """Mock del tracker di Rasa per simulare gli slot"""
        tracker = Mock()
        return tracker

    @pytest.fixture
    def mock_dispatcher(self):
        """Mock del dispatcher di Rasa per verificare i messaggi inviati"""
        dispatcher = Mock()
        return dispatcher

    @pytest.fixture
    def mock_domain(self):
        """Mock del domain di Rasa"""
        return {}


class TestActionLookupComune(TestActions):
    """Test per ActionLookupComune"""

    def test_name(self):
        """Verifica che il nome dell'azione sia corretto"""
        action = ActionLookupComune()
        assert action.name() == "action_lookup_comune"

    def test_lookup_comune_success(self, mock_tracker, mock_dispatcher, mock_domain):
        """Test ricerca comune con successo"""
        mock_tracker.get_slot.return_value = "1437324"

        action = ActionLookupComune()
        result = action.run(mock_dispatcher, mock_tracker, mock_domain)

        mock_tracker.get_slot.assert_called_once_with("id_controllo_ufficiale")
        mock_dispatcher.utter_message.assert_called_once_with(text="Il comune è TORRE LE NOCELLE.")
        assert result == []

    def test_lookup_comune_not_found(self, mock_tracker, mock_dispatcher, mock_domain):
        """Test ricerca comune non trovato"""
        mock_tracker.get_slot.return_value = "999999999"

        action = ActionLookupComune()
        result = action.run(mock_dispatcher, mock_tracker, mock_domain)

        mock_dispatcher.utter_message.assert_called_once_with(text="Non ho trovato il comune per questo id.")
        assert result == []

    def test_lookup_comune_no_slot(self, mock_tracker, mock_dispatcher, mock_domain):
        """Test quando lo slot id_controllo_ufficiale è vuoto"""
        mock_tracker.get_slot.return_value = None

        action = ActionLookupComune()
        result = action.run(mock_dispatcher, mock_tracker, mock_domain)

        mock_dispatcher.utter_message.assert_not_called()
        assert result == []

    def test_lookup_comune_invalid_id(self, mock_tracker, mock_dispatcher, mock_domain):
        """Test con ID non numerico"""
        mock_tracker.get_slot.return_value = "invalid_id"

        action = ActionLookupComune()

        with pytest.raises(ValueError):
            action.run(mock_dispatcher, mock_tracker, mock_domain)


class TestActionLookupProvincia(TestActions):
    """Test per ActionLookupProvincia"""

    def test_name(self):
        """Verifica che il nome dell'azione sia corretto"""
        action = ActionLookupProvincia()
        assert action.name() == "action_lookup_provincia"

    def test_lookup_provincia_success(self, mock_tracker, mock_dispatcher, mock_domain):
        """Test ricerca provincia con successo"""
        mock_tracker.get_slot.return_value = "1437445"

        action = ActionLookupProvincia()
        result = action.run(mock_dispatcher, mock_tracker, mock_domain)

        mock_tracker.get_slot.assert_called_once_with("id_controllo_ufficiale")
        mock_dispatcher.utter_message.assert_called_once_with(text="La provincia è Avellino.")
        assert result == []

    def test_lookup_provincia_not_found(self, mock_tracker, mock_dispatcher, mock_domain):
        """Test ricerca provincia non trovato"""
        mock_tracker.get_slot.return_value = "999999999"

        action = ActionLookupProvincia()
        result = action.run(mock_dispatcher, mock_tracker, mock_domain)

        mock_dispatcher.utter_message.assert_called_once_with(text="Non ho trovato la provincia per questo id.")
        assert result == []

    def test_lookup_provincia_no_slot(self, mock_tracker, mock_dispatcher, mock_domain):
        """Test quando lo slot id_controllo_ufficiale è vuoto"""
        mock_tracker.get_slot.return_value = None

        action = ActionLookupProvincia()
        result = action.run(mock_dispatcher, mock_tracker, mock_domain)

        mock_dispatcher.utter_message.assert_not_called()
        assert result == []


class TestActionLookupNC(TestActions):
    """Test per ActionLookupNC (Non Conformità)"""

    def test_name(self):
        """Verifica che il nome dell'azione sia corretto"""
        action = ActionLookupNC()
        assert action.name() == "action_lookup_nc"

    def test_lookup_nc_success(self, mock_tracker, mock_dispatcher, mock_domain):
        """Test ricerca non conformità con successo"""
        mock_tracker.get_slot.return_value = "1437674"

        action = ActionLookupNC()
        result = action.run(mock_dispatcher, mock_tracker, mock_domain)

        mock_tracker.get_slot.assert_called_once_with("id_controllo_ufficiale")
        mock_dispatcher.utter_message.assert_called_once_with(text="Non conformità: ETICHETTATURA ALIMENTI.")
        assert result == []

    def test_lookup_nc_not_found(self, mock_tracker, mock_dispatcher, mock_domain):
        """Test ricerca non conformità non trovato"""
        mock_tracker.get_slot.return_value = "999999999"

        action = ActionLookupNC()
        result = action.run(mock_dispatcher, mock_tracker, mock_domain)

        mock_dispatcher.utter_message.assert_called_once_with(text="Non ho trovato non conformità per questo id.")
        assert result == []

    def test_lookup_nc_no_slot(self, mock_tracker, mock_dispatcher, mock_domain):
        """Test quando lo slot id_controllo_ufficiale è vuoto"""
        mock_tracker.get_slot.return_value = None

        action = ActionLookupNC()
        result = action.run(mock_dispatcher, mock_tracker, mock_domain)

        mock_dispatcher.utter_message.assert_not_called()
        assert result == []


class TestActionLookupAnno(TestActions):
    """Test per ActionLookupAnno"""

    def test_name(self):
        """Verifica che il nome dell'azione sia corretto"""
        action = ActionLookupAnno()
        assert action.name() == "action_lookup_anno"

    def test_lookup_anno_success(self, mock_tracker, mock_dispatcher, mock_domain):
        """Test ricerca anno con successo"""
        mock_tracker.get_slot.return_value = "999999"

        action = ActionLookupAnno()
        result = action.run(mock_dispatcher, mock_tracker, mock_domain)

        mock_tracker.get_slot.assert_called_once_with("id_controllo_ufficiale")
        mock_dispatcher.utter_message.assert_called_once()
        assert "2021" in mock_dispatcher.utter_message.call_args[1]['text']
        assert result == []

    def test_lookup_anno_not_found(self, mock_tracker, mock_dispatcher, mock_domain):
        """Test ricerca anno non trovato"""
        mock_tracker.get_slot.return_value = "999999999"

        action = ActionLookupAnno()
        result = action.run(mock_dispatcher, mock_tracker, mock_domain)

        mock_dispatcher.utter_message.assert_called_once()
        assert "Non ho trovato" in mock_dispatcher.utter_message.call_args[1]['text']
        assert result == []

    def test_lookup_anno_no_slot(self, mock_tracker, mock_dispatcher, mock_domain):
        """Test quando lo slot id_controllo_ufficiale è vuoto"""
        mock_tracker.get_slot.return_value = None

        action = ActionLookupAnno()
        result = action.run(mock_dispatcher, mock_tracker, mock_domain)

        mock_dispatcher.utter_message.assert_not_called()
        assert result == []


class TestIntegration:
    """Test di integrazione per verificare il comportamento con dati reali"""

    def test_all_actions_with_same_id(self):
        """Test che tutte le azioni funzionino con lo stesso ID"""
        tracker = Mock()
        tracker.get_slot.return_value = "1437324"
        dispatcher = Mock()
        domain = {}

        # Test tutte le azioni
        actions = [
            ActionLookupComune(),
            ActionLookupProvincia(),
            ActionLookupNC(),
            ActionLookupAnno()
        ]

        expected_messages = [
            "Il comune è TORRE LE NOCELLE.",
            "La provincia è Avellino.",
            "Non conformità: TRACCIABILITA' E RINTRACCIABILITA' ALIMENTI.",
            "L'anno del controllo è 2020."
        ]

        for action, expected_msg in zip(actions, expected_messages):
            dispatcher.reset_mock()
            result = action.run(dispatcher, tracker, domain)
            dispatcher.utter_message.assert_called_once()
            call_text = dispatcher.utter_message.call_args[1]['text']
            if "anno" in expected_msg:
                assert "2020" in call_text
            else:
                assert expected_msg == call_text
            assert result == []

    def test_action_names_unique(self):
        """Verifica che tutti i nomi delle azioni siano unici"""
        actions = [
            ActionLookupComune(),
            ActionLookupProvincia(),
            ActionLookupNC(),
            ActionLookupAnno()
        ]

        action_names = [action.name() for action in actions]
        assert len(action_names) == len(set(action_names)), "I nomi delle azioni devono essere unici"


if __name__ == "__main__":
    pytest.main([__file__, "-v"])