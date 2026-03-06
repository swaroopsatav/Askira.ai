from rest_framework import serializers
from .models import (
    ForumCategory, Thread, Reply, ThreadLike, ReplyLike, Report, UserBan, 
    StudyGroup, StudyGroupMembership, StudyGroupPost, StudyGroupComment, 
    StudyGroupResource, StudyGroupEvent, StudyGroupEventAttendee
)
from users.serializers import UserSerializer
from .models import FlaggedPost
from rest_framework import serializers
from .models import DiscussionBoard, Topic, Post

class ForumCategorySerializer(serializers.ModelSerializer):
    class Meta:
        model = ForumCategory
        fields = ['id', 'name', 'description', 'slug', 'created_at', 'updated_at', 'order']
        read_only_fields = ['id', 'created_at', 'updated_at', 'slug']

class ThreadListSerializer(serializers.ModelSerializer):
    author = UserSerializer(read_only=True)
    category_name = serializers.CharField(source='category.name', read_only=True)
    replies_count = serializers.SerializerMethodField()
    likes_count = serializers.SerializerMethodField()

    class Meta:
        model = Thread
        fields = ['id', 'title', 'author', 'category', 'category_name', 'created_at', 
                  'updated_at', 'is_pinned', 'is_locked', 'views_count', 'slug', 
                  'replies_count', 'likes_count']
        read_only_fields = ['id', 'created_at', 'updated_at', 'views_count', 'slug', 
                           'replies_count', 'likes_count']

    def get_replies_count(self, obj):
        return obj.replies.count()

    def get_likes_count(self, obj):
        return obj.likes.count()

class ThreadDetailSerializer(serializers.ModelSerializer):
    author = UserSerializer(read_only=True)
    category_name = serializers.CharField(source='category.name', read_only=True)
    replies_count = serializers.SerializerMethodField()
    likes_count = serializers.SerializerMethodField()

    class Meta:
        model = Thread
        fields = ['id', 'title', 'content', 'author', 'category', 'category_name', 
                  'created_at', 'updated_at', 'is_pinned', 'is_locked', 
                  'views_count', 'slug', 'replies_count', 'likes_count']
        read_only_fields = ['id', 'created_at', 'updated_at', 'views_count', 
                           'slug', 'replies_count', 'likes_count']

    def get_replies_count(self, obj):
        return obj.replies.count()

    def get_likes_count(self, obj):
        return obj.likes.count()

class ThreadCreateUpdateSerializer(serializers.ModelSerializer):
    class Meta:
        model = Thread
        fields = ['id', 'title', 'content', 'category', 'is_pinned', 'is_locked']
        read_only_fields = ['id']

    def create(self, validated_data):
        # Set the author to the current user
        validated_data['author'] = self.context['request'].user
        return super().create(validated_data)

class ReplySerializer(serializers.ModelSerializer):
    author = UserSerializer(read_only=True)
    likes_count = serializers.SerializerMethodField()

    class Meta:
        model = Reply
        fields = ['id', 'thread', 'author', 'content', 'created_at', 
                  'updated_at', 'is_solution', 'likes_count']
        read_only_fields = ['id', 'created_at', 'updated_at', 'likes_count']

    def get_likes_count(self, obj):
        return obj.likes.count()

class ReplyCreateUpdateSerializer(serializers.ModelSerializer):
    class Meta:
        model = Reply
        fields = ['id', 'thread', 'content', 'is_solution']
        read_only_fields = ['id']

    def create(self, validated_data):
        # Set the author to the current user
        validated_data['author'] = self.context['request'].user
        return super().create(validated_data)

class ThreadLikeSerializer(serializers.ModelSerializer):
    class Meta:
        model = ThreadLike
        fields = ['id', 'thread', 'user', 'created_at']
        read_only_fields = ['id', 'user', 'created_at']

    def create(self, validated_data):
        # Set the user to the current user
        validated_data['user'] = self.context['request'].user
        return super().create(validated_data)

class ReplyLikeSerializer(serializers.ModelSerializer):
    class Meta:
        model = ReplyLike
        fields = ['id', 'reply', 'user', 'created_at']
        read_only_fields = ['id', 'user', 'created_at']

    def create(self, validated_data):
        # Set the user to the current user
        validated_data['user'] = self.context['request'].user
        return super().create(validated_data)

class ReportSerializer(serializers.ModelSerializer):
    class Meta:
        model = Report
        fields = ['id', 'reporter', 'content_type', 'thread', 'reply', 
                  'reason', 'details', 'status', 'created_at', 'updated_at']
        read_only_fields = ['id', 'reporter', 'created_at', 'updated_at', 'status']

    def create(self, validated_data):
        # Set the reporter to the current user
        validated_data['reporter'] = self.context['request'].user
        return super().create(validated_data)

class ReportUpdateSerializer(serializers.ModelSerializer):
    class Meta:
        model = Report
        fields = ['id', 'status', 'reviewed_by']
        read_only_fields = ['id', 'reviewed_by']

    def update(self, instance, validated_data):
        # Set the reviewed_by to the current user
        validated_data['reviewed_by'] = self.context['request'].user
        return super().update(instance, validated_data)

class UserBanSerializer(serializers.ModelSerializer):
    class Meta:
        model = UserBan
        fields = ['id', 'user', 'banned_by', 'reason', 'start_date', 'end_date', 'is_active']
        read_only_fields = ['id', 'banned_by', 'start_date']

    def create(self, validated_data):
        # Set the banned_by to the current user
        validated_data['banned_by'] = self.context['request'].user
        return super().create(validated_data)

class StudyGroupMembershipSerializer(serializers.ModelSerializer):
    user_username = serializers.CharField(source='user.username', read_only=True)
    class Meta:
        model = StudyGroupMembership
        fields = ['id', 'user', 'user_username','study_group','role', 'joined_at']
        read_only_fields = ['id', 'joined_at']

class StudyGroupMembershipCreateUpdateSerializer(serializers.ModelSerializer):
    class Meta:
        model = StudyGroupMembership
        fields = ['id', 'user', 'study_group', 'role']
        read_only_fields = ['id']

class StudyGroupListSerializer(serializers.ModelSerializer):
    creator = UserSerializer(read_only=True)
    members_count = serializers.SerializerMethodField()

    class Meta:
        model = StudyGroup
        fields = ['id', 'name', 'description', 'creator', 'is_private', 
                  'created_at', 'updated_at', 'slug', 'members_count']
        read_only_fields = ['id', 'created_at', 'updated_at', 'slug', 'members_count']

    def get_members_count(self, obj):
        return obj.members.count()

class StudyGroupDetailSerializer(serializers.ModelSerializer):
    creator = UserSerializer(read_only=True)
    members = serializers.SerializerMethodField()

    class Meta:
        model = StudyGroup
        fields = ['id', 'name', 'description', 'creator', 'members', 'is_private', 
                  'created_at', 'updated_at', 'slug']
        read_only_fields = ['id', 'created_at', 'updated_at', 'slug']

    def get_members(self, obj):
        memberships = obj.studygroupmembership_set.select_related('user').all()
        return [
            {
                'user': UserSerializer(membership.user).data,
                'role': membership.role,
                'joined_at': membership.joined_at
            }
            for membership in memberships
        ]

class StudyGroupCreateUpdateSerializer(serializers.ModelSerializer):
    class Meta:
        model = StudyGroup
        fields = ['id', 'name', 'description', 'is_private']
        read_only_fields = ['id']

    def create(self, validated_data):
        # Set the creator to the current user
        validated_data['creator'] = self.context['request'].user
        study_group = super().create(validated_data)

        # Add the creator as an admin member
        StudyGroupMembership.objects.create(
            user=validated_data['creator'],
            study_group=study_group,
            role='admin'
        )

        return study_group


# Study Group Post Serializers

class StudyGroupPostListSerializer(serializers.ModelSerializer):
    author = UserSerializer(read_only=True)
    study_group_name = serializers.CharField(source='study_group.name', read_only=True)
    comments_count = serializers.SerializerMethodField()

    class Meta:
        model = StudyGroupPost
        fields = ['id', 'title', 'author', 'study_group', 'study_group_name', 
                  'created_at', 'updated_at', 'is_pinned', 'is_announcement', 
                  'is_hidden', 'comments_count']
        read_only_fields = ['id', 'created_at', 'updated_at', 'is_hidden', 'comments_count']

    def get_comments_count(self, obj):
        return obj.comments.count()


class StudyGroupPostDetailSerializer(serializers.ModelSerializer):
    author = UserSerializer(read_only=True)
    study_group_name = serializers.CharField(source='study_group.name', read_only=True)
    comments_count = serializers.SerializerMethodField()
    comments = serializers.SerializerMethodField()

    class Meta:
        model = StudyGroupPost
        fields = ['id', 'title', 'content', 'author', 'study_group', 'study_group_name', 
                  'created_at', 'updated_at', 'is_pinned', 'is_announcement', 
                  'is_hidden', 'comments_count', 'comments']
        read_only_fields = ['id', 'created_at', 'updated_at', 'is_hidden', 
                           'comments_count', 'comments']

    def get_comments_count(self, obj):
        return obj.comments.count()

    def get_comments(self, obj):
        comments = obj.comments.filter(is_hidden=False).select_related('author').order_by('created_at')
        return StudyGroupCommentSerializer(comments, many=True).data


class StudyGroupPostCreateUpdateSerializer(serializers.ModelSerializer):
    class Meta:
        model = StudyGroupPost
        fields = ['id', 'title', 'content', 'study_group', 'is_pinned', 'is_announcement']
        read_only_fields = ['id']

    def create(self, validated_data):
        # Set the author to the current user
        validated_data['author'] = self.context['request'].user
        return super().create(validated_data)


# Study Group Comment Serializers

class StudyGroupCommentSerializer(serializers.ModelSerializer):
    author = UserSerializer(read_only=True)

    class Meta:
        model = StudyGroupComment
        fields = ['id', 'post', 'author', 'content', 'created_at', 'updated_at', 'is_hidden']
        read_only_fields = ['id', 'created_at', 'updated_at', 'is_hidden']


class StudyGroupCommentCreateUpdateSerializer(serializers.ModelSerializer):
    class Meta:
        model = StudyGroupComment
        fields = ['id', 'post', 'content']
        read_only_fields = ['id']

    def create(self, validated_data):
        # Set the author to the current user
        validated_data['author'] = self.context['request'].user
        return super().create(validated_data)


# Study Group Resource Serializers

class StudyGroupResourceListSerializer(serializers.ModelSerializer):
    author = UserSerializer(read_only=True)
    study_group_name = serializers.CharField(source='study_group.name', read_only=True)
    resource_type_display = serializers.CharField(source='get_resource_type_display', read_only=True)

    class Meta:
        model = StudyGroupResource
        fields = ['id', 'title', 'author', 'study_group', 'study_group_name', 
                  'resource_type', 'resource_type_display', 'created_at', 
                  'updated_at', 'is_hidden']
        read_only_fields = ['id', 'created_at', 'updated_at', 'is_hidden', 'resource_type_display']


class StudyGroupResourceDetailSerializer(serializers.ModelSerializer):
    author = UserSerializer(read_only=True)
    study_group_name = serializers.CharField(source='study_group.name', read_only=True)
    resource_type_display = serializers.CharField(source='get_resource_type_display', read_only=True)

    class Meta:
        model = StudyGroupResource
        fields = ['id', 'title', 'description', 'author', 'study_group', 'study_group_name', 
                  'resource_type', 'resource_type_display', 'url', 'file', 'content', 
                  'created_at', 'updated_at', 'is_hidden']
        read_only_fields = ['id', 'created_at', 'updated_at', 'is_hidden', 'resource_type_display']


class StudyGroupResourceCreateUpdateSerializer(serializers.ModelSerializer):
    class Meta:
        model = StudyGroupResource
        fields = ['id', 'title', 'description', 'study_group', 'resource_type', 
                  'url', 'file', 'content']
        read_only_fields = ['id']

    def create(self, validated_data):
        # Set the author to the current user
        validated_data['author'] = self.context['request'].user
        return super().create(validated_data)


# Study Group Event Serializers

class StudyGroupEventListSerializer(serializers.ModelSerializer):
    creator = UserSerializer(read_only=True)
    study_group_name = serializers.CharField(source='study_group.name', read_only=True)
    event_type_display = serializers.CharField(source='get_event_type_display', read_only=True)
    attendees_count = serializers.SerializerMethodField()

    class Meta:
        model = StudyGroupEvent
        fields = ['id', 'title', 'creator', 'study_group', 'study_group_name', 
                  'event_type', 'event_type_display', 'start_time', 'end_time', 
                  'is_online', 'is_cancelled', 'created_at', 'updated_at', 'attendees_count']
        read_only_fields = ['id', 'created_at', 'updated_at', 'attendees_count']

    def get_attendees_count(self, obj):
        return obj.attendees.filter(status='attending').count()


class StudyGroupEventDetailSerializer(serializers.ModelSerializer):
    creator = UserSerializer(read_only=True)
    study_group_name = serializers.CharField(source='study_group.name', read_only=True)
    event_type_display = serializers.CharField(source='get_event_type_display', read_only=True)
    attendees = serializers.SerializerMethodField()

    class Meta:
        model = StudyGroupEvent
        fields = ['id', 'title', 'description', 'creator', 'study_group', 'study_group_name', 
                  'event_type', 'event_type_display', 'start_time', 'end_time', 
                  'location', 'is_online', 'meeting_link', 'created_at', 'updated_at', 
                  'is_cancelled', 'cancelled_reason', 'attendees']
        read_only_fields = ['id', 'created_at', 'updated_at', 'attendees']

    def get_attendees(self, obj):
        attendees = obj.attendees.select_related('user').all()
        return StudyGroupEventAttendeeSerializer(attendees, many=True).data


class StudyGroupEventCreateUpdateSerializer(serializers.ModelSerializer):
    class Meta:
        model = StudyGroupEvent
        fields = ['id', 'title', 'description', 'study_group', 'event_type', 
                  'start_time', 'end_time', 'location', 'is_online', 'meeting_link', 
                  'is_cancelled', 'cancelled_reason']
        read_only_fields = ['id']

    def create(self, validated_data):
        # Set the creator to the current user
        validated_data['creator'] = self.context['request'].user
        return super().create(validated_data)


# Study Group Event Attendee Serializers

class StudyGroupEventAttendeeSerializer(serializers.ModelSerializer):
    user = UserSerializer(read_only=True)
    status_display = serializers.CharField(source='get_status_display', read_only=True)

    class Meta:
        model = StudyGroupEventAttendee
        fields = ['id', 'event', 'user', 'status', 'status_display', 'response_time', 'notes']
        read_only_fields = ['id', 'response_time', 'status_display']


class StudyGroupEventAttendeeCreateUpdateSerializer(serializers.ModelSerializer):
    class Meta:
        model = StudyGroupEventAttendee
        fields = ['id', 'event', 'status', 'notes']
        read_only_fields = ['id']

    def create(self, validated_data):
        # Set the user to the current user
        validated_data['user'] = self.context['request'].user
        return super().create(validated_data)



class DiscussionBoardSerializer(serializers.ModelSerializer):
    class Meta:
        model = DiscussionBoard
        fields = ['id', 'name', 'description']

class TopicSerializer(serializers.ModelSerializer):
    created_by_username = serializers.CharField(source='created_by.username', read_only=True)
    class Meta:
        model = Topic
        fields = ['id', 'board', 'title', 'created_by', 'created_by_username', 'created_at', 'pinned']

class PostSerializer(serializers.ModelSerializer):
    created_by_username = serializers.CharField(source='created_by.username', read_only=True)
    created_by_nickname = serializers.CharField(source='created_by.userprofile.nickname', read_only=True)
    created_by_avatar = serializers.ImageField(source='created_by.userprofile.avatar', read_only=True)
    class Meta:
        model = Post
        fields = [
            'id', 'topic', 'message', 'created_by', 'created_by_username',
            'created_by_nickname', 'created_by_avatar', 'created_at'
        ]

class StudyGroupSerializer(serializers.ModelSerializer):
    created_by_username = serializers.CharField(source='created_by.username', read_only=True)
    members = StudyGroupMembershipSerializer(source='studygroupmembership_set', many=True, read_only=True)

    class Meta:
        model = StudyGroup
        fields = ['id', 'board', 'name', 'description', 'created_by', 'created_by_username', 'created_at', 'members']

class FlaggedPostSerializer(serializers.ModelSerializer):
    flagged_by_username = serializers.CharField(source='flagged_by.username', read_only=True)
    class Meta:
        model = FlaggedPost
        fields = ['id', 'post', 'flagged_by', 'flagged_by_username', 'reason', 'created_at']