import django.db.models.deletion
from django.db import migrations, models


class Migration(migrations.Migration):

    dependencies = [
        ('learning', '0003_quiz_creator'),
    ]

    operations = [
        migrations.AddField(
            model_name='material',
            name='import_key',
            field=models.CharField(editable=False, max_length=64, null=True, unique=True),
        ),
        migrations.AddField(
            model_name='quiz',
            name='import_key',
            field=models.CharField(editable=False, max_length=64, null=True, unique=True),
        ),
        migrations.AddField(
            model_name='quiz',
            name='university',
            field=models.ForeignKey(blank=True, null=True, on_delete=django.db.models.deletion.SET_NULL, to='learning.university'),
        ),
        migrations.AlterField(
            model_name='quiz',
            name='language',
            field=models.CharField(choices=[('az', 'Azərbaycan dili'), ('en', 'English'), ('bi', 'AZ / EN')], default='en', max_length=2),
        ),
        migrations.CreateModel(
            name='Offering',
            fields=[
                ('id', models.BigAutoField(auto_created=True, primary_key=True, serialize=False, verbose_name='ID')),
                ('university_az', models.CharField(max_length=180)),
                ('subject_az', models.CharField(max_length=120)),
                ('source_code', models.CharField(max_length=30)),
                ('subject', models.ForeignKey(on_delete=django.db.models.deletion.CASCADE, to='learning.subject')),
                ('university', models.ForeignKey(on_delete=django.db.models.deletion.CASCADE, to='learning.university')),
            ],
            options={
                'constraints': [models.UniqueConstraint(fields=('university', 'subject'), name='unique_offering')],
            },
        ),
    ]
