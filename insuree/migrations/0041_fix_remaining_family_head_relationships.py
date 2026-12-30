from django.db import migrations
from django.db.models import F

RELATION_HEAD_OF_FAMILY = 1
RELATION_SPOUSE = 2


def fix_remaining_family_head_relationships(apps, schema_editor):
    """Corrige les chefs de ménage restants enregistrés avec la relation 2.

    La migration 0040 ne corrigeait les chefs que lorsqu'un membre non-chef
    portait la relation 1. Certains ménages ont leur chef en relation 2
    (« Conjoint ») sans membre non-chef en relation 1 : la présente migration
    recherche indépendamment les assurés qui sont à la fois chefs référencés par
    tblFamilies.InsureeID et membres de ce même ménage, puis les remet en
    relation 1 (« Chef de ménage ») avec IsHead = True.
    """
    Insuree = apps.get_model("insuree", "Insuree")

    Insuree.objects.filter(
        validity_to__isnull=True,
        relationship_id=RELATION_SPOUSE,
        family__validity_to__isnull=True,
        family__head_insuree_id=F("id"),
    ).update(
        relationship_id=RELATION_HEAD_OF_FAMILY,
        head=True,
    )


class Migration(migrations.Migration):

    dependencies = [
        ("insuree", "0040_fix_head_spouse_relationships"),
    ]

    operations = [
        migrations.RunPython(fix_remaining_family_head_relationships, migrations.RunPython.noop),
    ]
