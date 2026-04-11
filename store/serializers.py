from rest_framework import serializers
from .models import Product, Variation, ReviewRating, ProductGallery
from category.models import Category


class CategorySerializer(serializers.ModelSerializer):
    class Meta:
        model = Category
        fields = ['id', 'category_name', 'slug', 'description', 'cat_image']


class VariationSerializer(serializers.ModelSerializer):
    class Meta:
        model = Variation
        fields = ['id', 'variation_category', 'variation_value', 'is_active']


class ProductGallerySerializer(serializers.ModelSerializer):
    class Meta:
        model = ProductGallery
        fields = ['id', 'image']


class ReviewRatingSerializer(serializers.ModelSerializer):
    user_name = serializers.CharField(source='user.full_name', read_only=True)

    class Meta:
        model = ReviewRating
        fields = [
            'id', 'user', 'user_name', 'reviewer_name', 'reviewer_email',
            'subject', 'review', 'rating', 'created_at',
        ]


class ProductSerializer(serializers.ModelSerializer):
    category = CategorySerializer(read_only=True)
    category_id = serializers.IntegerField(write_only=True, required=False)
    variations = VariationSerializer(many=True, read_only=True)
    gallery = ProductGallerySerializer(many=True, read_only=True, source='productgallery_set')
    reviews = ReviewRatingSerializer(many=True, read_only=True, source='reviewrating_set')
    average_rating = serializers.SerializerMethodField()
    review_count = serializers.SerializerMethodField()
    
    class Meta:
        model = Product
        fields = [
            'id', 'product_name', 'slug', 'description', 'price', 
            'images', 'stock', 'is_available', 'category', 'category_id',
            'created_date', 'modified_date', 'variations', 'gallery',
            'reviews', 'average_rating', 'review_count'
        ]
    
    def get_average_rating(self, obj):
        return obj.averageReview()
    
    def get_review_count(self, obj):
        return obj.countReview()
