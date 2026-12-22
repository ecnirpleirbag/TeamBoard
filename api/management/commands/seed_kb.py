from django.core.management.base import BaseCommand

from api.models import KBEntry

SEED_ENTRIES = [
    {
        'question': 'What is select_related in Django ORM?',
        'answer': (
            'select_related performs a SQL JOIN and fetches related ForeignKey or '
            'OneToOneField objects in a single database query, preventing N+1 query problems.'
        ),
        'category': KBEntry.Category.DATABASE,
    },
    {
        'question': 'When should I use prefetch_related instead of select_related?',
        'answer': (
            'Use prefetch_related for ManyToManyField and reverse ForeignKey relationships, '
            'while select_related is best for single-valued ForeignKey and OneToOneField links.'
        ),
        'category': KBEntry.Category.DATABASE,
    },
    {
        'question': 'How does transaction.atomic() work in Django?',
        'answer': (
            'transaction.atomic() wraps database operations in a single database transaction. '
            'If any exception occurs inside the block, all changes are rolled back together.'
        ),
        'category': KBEntry.Category.DATABASE,
    },
    {
        'question': 'What is a JWT token and how is it used in REST APIs?',
        'answer': (
            'A JSON Web Token (JWT) is a signed, stateless credential sent in the Authorization '
            'Bearer header to authenticate API requests without server-side session storage.'
        ),
        'category': KBEntry.Category.API,
    },
    {
        'question': 'How do I configure SimpleJWT authentication in Django REST Framework?',
        'answer': (
            'Add rest_framework_simplejwt.authentication.JWTAuthentication to '
            'DEFAULT_AUTHENTICATION_CLASSES in REST_FRAMEWORK settings so endpoints require a JWT.'
        ),
        'category': KBEntry.Category.FRAMEWORK,
    },
    {
        'question': 'When should I use Q objects in Django?',
        'answer': (
            'Use Django Q objects when you need complex queries with OR (|), AND (&), or NOT (~) '
            'logic, such as searching across multiple fields with __icontains.'
        ),
        'category': KBEntry.Category.DATABASE,
    },
    {
        'question': 'How do Django post_save signals work?',
        'answer': (
            'A post_save signal fires immediately after a model save() completes. Connect a '
            'receiver function in AppConfig.ready() to auto-create related profile records.'
        ),
        'category': KBEntry.Category.FRAMEWORK,
    },
    {
        'question': 'Why should API keys be generated on the server with secrets.token_urlsafe?',
        'answer': (
            'Server-side generation using Python secrets.token_urlsafe(32) produces '
            'cryptographically strong random tokens that clients cannot forge or guess.'
        ),
        'category': KBEntry.Category.API,
    },
    {
        'question': 'How do you run PostgreSQL in Docker for local backend development?',
        'answer': (
            'Define a postgres service in docker-compose.yml, pass POSTGRES_DB, POSTGRES_USER, '
            'and POSTGRES_PASSWORD from a .env file, and map port 5432.'
        ),
        'category': KBEntry.Category.CLOUD,
    },
    {
        'question': 'What is the difference between 401 Unauthorized and 403 Forbidden?',
        'answer': (
            '401 Unauthorized means the request lacks valid authentication credentials (like a '
            'missing JWT), while 403 Forbidden means the user is authenticated but lacks permission.'
        ),
        'category': KBEntry.Category.API,
    },
    {
        'question': 'How should sensitive database credentials be managed in Django?',
        'answer': (
            'Store database passwords and secret keys in a .env file excluded from Git, and load '
            'them in settings.py using python-dotenv and os.environ.get().'
        ),
        'category': KBEntry.Category.GENERAL,
    },
    {
        'question': 'How do you aggregate usage metrics in Django ORM?',
        'answer': (
            'Use aggregate(Count("id")) for totals and values("field").annotate(count=Count("id")) '
            'to compute grouped counts such as top search terms.'
        ),
        'category': KBEntry.Category.DATABASE,
    },
]


class Command(BaseCommand):
    help = 'Seed the Knowledge Base with initial Q&A entries.'

    def handle(self, *args, **options):
        created_count = 0
        for item in SEED_ENTRIES:
            _, created = KBEntry.objects.get_or_create(
                question=item['question'],
                defaults={
                    'answer': item['answer'],
                    'category': item['category'],
                },
            )
            if created:
                created_count += 1

        self.stdout.write(
            self.style.SUCCESS(
                f'Seeded {created_count} new KB entries (total: {KBEntry.objects.count()}).'
            )
        )
