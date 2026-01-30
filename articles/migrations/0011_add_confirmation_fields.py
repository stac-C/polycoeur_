from django.db import migrations, models


class Migration(migrations.Migration):

    dependencies = [
        ('articles', '0010_newslettersubscriber'),
    ]

    operations = [
        migrations.AddField(
            model_name='newslettersubscriber',
            name='confirmation_token',
            field=models.CharField(max_length=64, null=True, blank=True, unique=True),
        ),
        migrations.AddField(
            model_name='newslettersubscriber',
            name='confirmed_at',
            field=models.DateTimeField(null=True, blank=True),
        ),
    ]
