from django.contrib.auth.models import User
from django.test import TestCase
from django.urls import reverse

from .models import BlogPost


class BlogPostTests(TestCase):
    def setUp(self):
        self.user = User.objects.create_user('alice', password='testpass123')
        self.other = User.objects.create_user('bob', password='testpass123')

    def test_posts_are_ordered_newest_first(self):
        older = BlogPost.objects.create(owner=self.user, title='Older', text='Old text')
        newer = BlogPost.objects.create(owner=self.user, title='Newer', text='New text')
        response = self.client.get(reverse('blogs:index'))
        posts = list(response.context['posts'])
        self.assertEqual(posts, [newer, older])

    def test_empty_state_is_displayed(self):
        response = self.client.get(reverse('blogs:index'))
        self.assertContains(response, 'Публикаций пока нет.')

    def test_reading_is_public(self):
        post = BlogPost.objects.create(owner=self.user, title='Public post', text='Body')
        response = self.client.get(reverse('blogs:post_detail', args=[post.id]))
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, 'Public post')

    def test_create_requires_login(self):
        response = self.client.get(reverse('blogs:new_post'))
        self.assertEqual(response.status_code, 302)
        self.assertIn('/users/login/', response['Location'])

    def test_owner_is_assigned_on_create(self):
        self.client.login(username='alice', password='testpass123')
        self.client.post(reverse('blogs:new_post'), {'title': 'Mine', 'text': 'Body'})
        post = BlogPost.objects.get(title='Mine')
        self.assertEqual(post.owner, self.user)

    def test_author_can_edit_post(self):
        post = BlogPost.objects.create(owner=self.user, title='Before', text='Body')
        self.client.login(username='alice', password='testpass123')
        self.client.post(reverse('blogs:edit_post', args=[post.id]), {'title': 'After', 'text': 'Body'})
        post.refresh_from_db()
        self.assertEqual(post.title, 'After')

    def test_cannot_edit_other_post(self):
        post = BlogPost.objects.create(owner=self.other, title='Other', text='Body')
        self.client.login(username='alice', password='testpass123')
        response = self.client.post(
            reverse('blogs:edit_post', args=[post.id]),
            {'title': 'Hacked', 'text': 'Changed'},
        )
        self.assertEqual(response.status_code, 404)
        post.refresh_from_db()
        self.assertEqual(post.title, 'Other')

    def test_missing_id_returns_404(self):
        response = self.client.get(reverse('blogs:post_detail', args=[999]))
        self.assertEqual(response.status_code, 404)

    def test_registration(self):
        response = self.client.post(
            reverse('users:register'),
            {
                'username': 'charlie',
                'password1': 'complexpass123',
                'password2': 'complexpass123',
            },
        )
        self.assertEqual(response.status_code, 302)
        self.assertTrue(User.objects.filter(username='charlie').exists())

    def test_logout_only_through_post(self):
        self.client.login(username='alice', password='testpass123')
        self.client.get(reverse('users:logout'))
        response = self.client.get(reverse('blogs:new_post'))
        self.assertEqual(response.status_code, 200)
        self.client.post(reverse('users:logout'))
        response = self.client.get(reverse('blogs:new_post'))
        self.assertEqual(response.status_code, 302)
