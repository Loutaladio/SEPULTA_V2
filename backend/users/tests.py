"""Tests pour l'application Users."""
from django.test import TestCase
from django.contrib.auth import get_user_model

User = get_user_model()


class UserModelTest(TestCase):
    """Tests pour le modèle User personnalisé."""

    def setUp(self):
        self.user = User.objects.create_user(
            username='testuser',
            email='test@example.com',
            password='testpass123',
            first_name='Test',
            last_name='User',
            role='client'
        )

    def test_user_creation(self):
        """Test qu'un utilisateur peut être créé."""
        self.assertEqual(self.user.username, 'testuser')
        self.assertEqual(self.user.email, 'test@example.com')
        self.assertEqual(self.user.first_name, 'Test')
        self.assertEqual(self.user.last_name, 'User')
        self.assertEqual(self.user.role, 'client')
        self.assertTrue(self.user.is_active)
        self.assertFalse(self.user.is_staff)

    def test_user_str_representation(self):
        """Test de la représentation en chaîne de l'utilisateur."""
        self.assertEqual(str(self.user), 'testuser')

    def test_user_is_client_property(self):
        """Test de la propriété is_client."""
        self.assertTrue(self.user.is_client)
        self.assertFalse(self.user.is_admin)
        self.assertFalse(self.user.is_staff_member)
        self.assertFalse(self.user.is_field_agent)