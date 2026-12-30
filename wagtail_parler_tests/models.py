# Django imports
from django.db import models
from django.utils.translation import gettext_lazy as _

# Third Party
from modelcluster.fields import ParentalKey
from modelcluster.models import ClusterableModel
from parler.models import TranslatableModel
from parler.models import TranslatedFields
from wagtail import blocks
from wagtail.admin.panels import FieldPanel
from wagtail.admin.panels import InlinePanel
from wagtail.admin.panels import ObjectList
from wagtail.fields import StreamField
from wagtail.models import RevisionMixin

# wagtail / parler
from wagtail_parler.models import ParlerPreviewableMixin
from wagtail_parler.models import WagtailParlerModel


class QABlock(blocks.StructBlock):
    text = blocks.TextBlock(label="Question")


class BaseFood(RevisionMixin, ParlerPreviewableMixin, WagtailParlerModel):
    yum_rating = models.PositiveSmallIntegerField(
        verbose_name=_("Score de miam"), blank=False, null=False
    )
    vegetarian = models.BooleanField(
        verbose_name=_("Vegetarian"),
        blank=False,
        null=False,
        default=False,
    )
    vegan = models.BooleanField(
        verbose_name=_("Vegan"),
        blank=False,
        null=False,
        default=False,
    )
    slug = models.SlugField(
        verbose_name=_("Slug"),
        blank=False,
        null=False,
    )
    translations = {
        "name": models.CharField(_("Nom"), max_length=255, blank=False, null=False),
        "summary": models.TextField(_("Résumé"), blank=False, null=False),
        "content": models.TextField(_("Contenu"), blank=False, null=False),
        "qa": StreamField(
            [
                ("QaBlock", QABlock(label="QA")),
            ],
            verbose_name=_("Some QA"),
            blank=True,
            null=True,
            collapsed=True,
            use_json_field=True,
        ),
    }

    class Meta:
        abstract = True
        verbose_name = _("Nourriture")
        verbose_name_plural = _("Nourritures")

    def __str__(self) -> str:
        return self.safe_translation_getter("name", any_language=True)

    def get_preview_template(self, request, mode_name):
        return "wagtail_parler_tests/food_preview.html"


class Food(BaseFood):
    translations = TranslatedFields(**BaseFood.translations)

    class Meta:
        verbose_name = _("Nourriture - auto edit handlers")
        verbose_name_plural = _("Nourritures - auto edit handlers")


class FoodWithPanelsInsideModel(BaseFood):
    """
    Because modeladmin can't manage proxy models, we need to duplicate our models to tests
    """

    translations = TranslatedFields(**BaseFood.translations)

    panels = [
        FieldPanel("yum_rating"),
        ObjectList(heading=_("Régime"), children=[FieldPanel("vegetarian"), FieldPanel("vegan")]),
    ]

    class Meta:
        verbose_name = _("Nourriture - panels inside model")
        verbose_name_plural = _("Nourritures - panels inside model")


class FoodWithEditHandler(BaseFood):
    """
    Because modeladmin can't manage proxy models, we need to duplicate our models to tests
    """

    translations = TranslatedFields(**BaseFood.translations)
    edit_handler = ObjectList(
        children=[
            FieldPanel("yum_rating"),
            ObjectList(
                heading=_("Régime"), children=[FieldPanel("vegetarian"), FieldPanel("vegan")]
            ),
        ],
    )

    class Meta:
        verbose_name = _("Nourriture - edit_handler but auto translations")
        verbose_name_plural = _("Nourritures - edit_handler but auto translations")


class FoodWithEmptyEditHandler(BaseFood):
    """
    Because modeladmin can't manage proxy models, we need to duplicate our models to tests
    """

    translations = TranslatedFields(**BaseFood.translations)

    class Meta:
        verbose_name = _("Nourriture - edit__handler with empty i18n handlers")
        verbose_name_plural = _("Nourritures - edit__handler with empty i18n handlers")


class FoodWithSpecificEditHandler(BaseFood):
    """
    Because modeladmin can't manage proxy models, we need to duplicate our models to tests
    """

    translations = TranslatedFields(**BaseFood.translations)

    class Meta:
        verbose_name = _("Nourriture - edit__handler with specific i18n handlers")
        verbose_name_plural = _("Nourritures - edit__handler with specific i18n handlers")


class WeirdFood(BaseFood):
    weird_translations = TranslatedFields(**BaseFood.translations)

    class Meta:
        verbose_name = _("Nourriture - non standard translations field")
        verbose_name_plural = _("Nourritures - non standard translations field")


class Ingredient(TranslatableModel):
    translations = TranslatedFields(name=models.CharField(max_length=100))


class FoodWithInlinePanel(ClusterableModel, BaseFood):
    translations = TranslatedFields(**BaseFood.translations)

    panels = [
        FieldPanel("yum_rating"),
        ObjectList(heading=_("Régime"), children=[FieldPanel("vegetarian"), FieldPanel("vegan")]),
        InlinePanel("ingredients"),
    ]

    class Meta:
        verbose_name = _("Nourriture - inline panel")
        verbose_name_plural = _("Nourritures - inline panel")


class FoodIngredient(models.Model):
    food = ParentalKey(
        FoodWithInlinePanel,
        related_name="ingredients",
        on_delete=models.CASCADE,
    )
    ingredient = models.ForeignKey(
        Ingredient,
        on_delete=models.PROTECT,
    )
    panels = [
        FieldPanel("ingredient"),
    ]

    class Meta:
        unique_together = ["food", "ingredient"]
