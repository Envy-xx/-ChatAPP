<template>
  <view class="page">
    <view class="topbar">
      <view>
        <text class="title">群聊</text>
        <text class="subtitle">成员邀请需先由好友同意，再由群主审批入群</text>
      </view>
      <button class="create-btn" @tap="showCreatePanel">新建</button>
    </view>

    <view v-if="invitations.length" class="notice-panel">
      <view class="notice-head">
        <text class="notice-title">系统通知</text>
        <text class="notice-count">{{ invitations.length }} 条待处理</text>
      </view>
      <view v-for="item in invitations" :key="item.id" class="notice-item">
        <image class="notice-avatar" :src="item.avatar" mode="aspectFill"></image>
        <view class="notice-main">
          <text class="notice-text">{{ item.text }}</text>
          <text class="notice-time">{{ formatTime(item.createdAt) }}</text>
        </view>
        <button class="notice-btn ghost" @tap="rejectInvite(item)">拒绝</button>
        <button class="notice-btn" @tap="confirmInvite(item)">{{ item.ownerApproval ? '同意' : '接受' }}</button>
      </view>
    </view>

    <scroll-view scroll-y class="group-list" refresher-enabled :refresher-triggered="refreshing" @refresherrefresh="refresh">
      <view v-for="group in groups" :key="group.id" class="group-item" @tap="openChat(group)">
        <image class="group-avatar" :src="group.avatar" mode="aspectFill"></image>
        <view class="group-main">
          <view class="group-head">
            <text class="group-name">{{ group.name }}</text>
            <text class="group-count">{{ group.count }}人</text>
          </view>
          <text class="group-last">{{ group.last }}</text>
        </view>
        <text v-if="group.unread" class="unread">{{ group.unread }}</text>
      </view>
      <view v-if="!loading && groups.length === 0" class="empty-text">暂无群聊</view>
    </scroll-view>

    <view v-if="createVisible" class="sheet-mask" @tap="hideCreatePanel">
      <view class="sheet" @tap.stop>
        <text class="sheet-title">创建群聊</text>
        <input v-model="groupTitle" class="sheet-input" placeholder="输入群聊名称" placeholder-class="placeholder" />
        <view class="select-head">
          <text class="select-title">选择要邀请的好友</text>
          <text class="select-count">已选 {{ selectedFriendIds.length }}</text>
        </view>
        <scroll-view scroll-y class="friend-picker">
          <view v-for="friend in friends" :key="friend.id" class="friend-row" @tap="toggleFriend(friend.id)">
            <image class="friend-avatar" :src="friend.avatar" mode="aspectFill"></image>
            <text class="friend-name">{{ friend.name }}</text>
            <text class="check" :class="{ active: selectedFriendIds.includes(friend.id) }">✓</text>
          </view>
          <view v-if="friends.length === 0" class="friend-empty">暂无好友可邀请</view>
        </scroll-view>
        <text class="sheet-desc">群主创建群聊时，好友同意邀请后即可加入。</text>
        <view class="sheet-actions">
          <button class="sheet-btn ghost" @tap="hideCreatePanel">取消</button>
          <button class="sheet-btn" :loading="creating" :disabled="creating" @tap="confirmCreateGroup">创建</button>
        </view>
      </view>
    </view>
  </view>
</template>

<script>
import {
  acceptGroupInvitationApi,
  approveGroupInvitationApi,
  createGroupConversationApi,
  listConversationsApi,
  listGroupInvitationsApi,
  rejectGroupInvitationApi
} from '../../api/conversations.js'
import { listFriendsApi } from '../../api/friends.js'

export default {
  data() {
    return {
      loading: false,
      refreshing: false,
      creating: false,
      createVisible: false,
      groupTitle: '',
      groups: [],
      invitations: [],
      friends: [],
      selectedFriendIds: []
    }
  },
  onShow() {
    this.loadData()
  },
  methods: {
    async loadData() {
      this.loading = true
      try {
        const [conversations, invitations] = await Promise.all([
          listConversationsApi(),
          listGroupInvitationsApi()
        ])
        this.groups = (conversations || [])
          .filter(item => item.type === 'group')
          .map(this.formatGroup)
        this.invitations = (invitations || []).map(this.formatInvitation)
      } catch (error) {
        uni.showToast({ title: error.message || '群聊加载失败', icon: 'none' })
      } finally {
        this.loading = false
        this.refreshing = false
      }
    },
    refresh() {
      this.refreshing = true
      this.loadData()
    },
    async showCreatePanel() {
      this.groupTitle = ''
      this.selectedFriendIds = []
      this.createVisible = true
      try {
        const list = await listFriendsApi()
        this.friends = (list || []).map(this.formatFriend)
      } catch (error) {
        uni.showToast({ title: error.message || '好友加载失败', icon: 'none' })
      }
    },
    hideCreatePanel() {
      if (this.creating) return
      this.createVisible = false
    },
    toggleFriend(friendId) {
      this.selectedFriendIds = this.selectedFriendIds.includes(friendId)
        ? this.selectedFriendIds.filter(id => id !== friendId)
        : [...this.selectedFriendIds, friendId]
    },
    async confirmCreateGroup() {
      const title = this.groupTitle.trim()
      if (!title) {
        uni.showToast({ title: '请输入群聊名称', icon: 'none' })
        return
      }
      this.creating = true
      try {
        const group = await createGroupConversationApi({
          title,
          memberIds: this.selectedFriendIds
        })
        this.groups.unshift(this.formatGroup(group))
        this.createVisible = false
        uni.showToast({ title: this.selectedFriendIds.length ? '邀请已发送' : '群聊已创建', icon: 'success' })
      } catch (error) {
        uni.showToast({ title: error.message || '创建失败', icon: 'none' })
      } finally {
        this.creating = false
      }
    },
    async confirmInvite(item) {
      try {
        const group = item.ownerApproval
          ? await approveGroupInvitationApi(item.id)
          : await acceptGroupInvitationApi(item.id)
        this.invitations = this.invitations.filter(invite => invite.id !== item.id)
        if (group && group.id) {
          this.upsertGroup(this.formatGroup(group))
          uni.showToast({ title: item.ownerApproval ? '已同意入群' : '已加入群聊', icon: 'success' })
        } else {
          uni.showToast({ title: '已同意，等待群主审批', icon: 'none' })
        }
      } catch (error) {
        uni.showToast({ title: error.message || '操作失败', icon: 'none' })
      }
    },
    async rejectInvite(item) {
      try {
        await rejectGroupInvitationApi(item.id)
        this.invitations = this.invitations.filter(invite => invite.id !== item.id)
        uni.showToast({ title: '已拒绝', icon: 'none' })
      } catch (error) {
        uni.showToast({ title: error.message || '操作失败', icon: 'none' })
      }
    },
    upsertGroup(group) {
      this.groups = [group, ...this.groups.filter(item => item.id !== group.id)]
    },
    formatFriend(item) {
      const name = item.remark || item.nickname || item.account || '好友'
      return {
        id: item.id,
        name,
        avatar: item.avatarUrl || `https://dummyimage.com/100x100/12a8f4/fff&text=${encodeURIComponent(name.slice(0, 1))}`
      }
    },
    formatInvitation(item) {
      const groupName = item.groupName || '群聊'
      const ownerApproval = !!item.ownerApproval
      return {
        id: item.id,
        groupName,
        ownerApproval,
        createdAt: item.createdAt,
        text: ownerApproval
          ? `${item.inviteeName || '好友'} 已同意加入 ${groupName}，等待你的审批`
          : `${item.inviterName || '好友'} 邀请你加入 ${groupName}`,
        avatar: item.groupAvatarUrl || `https://dummyimage.com/100x100/12a8f4/fff&text=${encodeURIComponent(groupName.slice(0, 1))}`
      }
    },
    formatGroup(item) {
      const name = item.title || '未命名群聊'
      return {
        id: item.id,
        name,
        groupTitle: item.groupTitle || name,
        groupRemark: item.groupRemark || '',
        memberNickname: item.memberNickname || '',
        owner: !!item.owner,
        ownerId: item.ownerId,
        count: item.memberCount || 1,
        unread: item.unreadCount || 0,
        last: item.lastMessagePreview || '暂无消息',
        avatar: item.avatarUrl || `https://dummyimage.com/120x120/12a8f4/ffffff&text=${encodeURIComponent(name.slice(0, 1))}`
      }
    },
    formatTime(value) {
      if (!value) return ''
      const date = new Date(value)
      if (Number.isNaN(date.getTime())) return ''
      return `${String(date.getHours()).padStart(2, '0')}:${String(date.getMinutes()).padStart(2, '0')}`
    },
    openChat(group) {
      const params = [
        `conversationId=${group.id}`,
        'type=group',
        `name=${encodeURIComponent(group.name)}`,
        `groupTitle=${encodeURIComponent(group.groupTitle || group.name)}`,
        `groupRemark=${encodeURIComponent(group.groupRemark || '')}`,
        `memberNickname=${encodeURIComponent(group.memberNickname || '')}`,
        `avatar=${encodeURIComponent(group.avatar)}`,
        `owner=${group.owner ? '1' : '0'}`
      ].join('&')
      uni.navigateTo({ url: `/pages/chat/chat?${params}` })
    }
  }
}
</script>

<style scoped>
.page {
  min-height: 100vh;
  padding: 28rpx;
  background: #f7f7f7;
}

.topbar,
.notice-head,
.group-head,
.select-head,
.friend-row,
.sheet-actions {
  display: flex;
  align-items: center;
  justify-content: space-between;
}

.topbar {
  padding: 10rpx 4rpx 24rpx;
}

.title,
.subtitle,
.notice-title,
.notice-text,
.notice-time,
.group-last,
.sheet-title,
.sheet-desc,
.select-title {
  display: block;
}

.title {
  color: #111;
  font-size: 42rpx;
  font-weight: 800;
}

.subtitle {
  margin-top: 8rpx;
  color: #888;
  font-size: 24rpx;
}

.create-btn,
.sheet-btn {
  height: 64rpx;
  line-height: 64rpx;
  margin: 0;
  border-radius: 18rpx;
  color: #fff;
  font-size: 26rpx;
  background: #12a8f4;
}

.create-btn {
  width: 128rpx;
}

.notice-panel {
  padding: 22rpx;
  margin-bottom: 20rpx;
  border-radius: 22rpx;
  background: #fff;
}

.notice-title {
  color: #111;
  font-size: 30rpx;
  font-weight: 700;
}

.notice-count,
.select-count {
  color: #12a8f4;
  font-size: 24rpx;
}

.notice-item {
  display: flex;
  align-items: center;
  padding-top: 20rpx;
}

.notice-avatar,
.friend-avatar {
  width: 72rpx;
  height: 72rpx;
  margin-right: 16rpx;
  border-radius: 18rpx;
  background: #e8e8e8;
}

.notice-main {
  flex: 1;
  min-width: 0;
}

.notice-text {
  color: #222;
  font-size: 26rpx;
  overflow: hidden;
  white-space: nowrap;
  text-overflow: ellipsis;
}

.notice-time {
  margin-top: 6rpx;
  color: #999;
  font-size: 22rpx;
}

.notice-btn {
  width: 88rpx;
  height: 56rpx;
  line-height: 56rpx;
  margin-left: 10rpx;
  border-radius: 16rpx;
  color: #fff;
  font-size: 24rpx;
  background: #12a8f4;
}

.notice-btn.ghost,
.sheet-btn.ghost {
  color: #555;
  background: #f0f0f0;
}

.group-list {
  height: calc(100vh - 142rpx);
}

.group-item {
  display: flex;
  align-items: center;
  min-height: 126rpx;
  padding: 22rpx 24rpx;
  margin-bottom: 18rpx;
  border-radius: 20rpx;
  background: #fff;
}

.group-avatar {
  width: 92rpx;
  height: 92rpx;
  border-radius: 22rpx;
  margin-right: 22rpx;
  background: #e8e8e8;
}

.group-main {
  flex: 1;
  min-width: 0;
}

.group-name {
  flex: 1;
  min-width: 0;
  color: #111;
  font-size: 31rpx;
  font-weight: 700;
  overflow: hidden;
  white-space: nowrap;
  text-overflow: ellipsis;
}

.group-count {
  margin-left: 16rpx;
  color: #999;
  font-size: 23rpx;
}

.group-last {
  margin-top: 10rpx;
  color: #888;
  font-size: 25rpx;
  overflow: hidden;
  white-space: nowrap;
  text-overflow: ellipsis;
}

.unread {
  min-width: 36rpx;
  height: 36rpx;
  padding: 0 10rpx;
  border-radius: 18rpx;
  color: #fff;
  text-align: center;
  line-height: 36rpx;
  font-size: 22rpx;
  background: #ff4d4f;
}

.empty-text,
.friend-empty {
  padding: 70rpx 24rpx;
  color: #999;
  text-align: center;
  font-size: 26rpx;
}

.sheet-mask {
  position: fixed;
  left: 0;
  right: 0;
  top: 0;
  bottom: 0;
  z-index: 10;
  display: flex;
  align-items: flex-end;
  background: rgba(0, 0, 0, .28);
}

.sheet {
  box-sizing: border-box;
  width: 100%;
  max-height: 86vh;
  padding: 34rpx 30rpx calc(34rpx + env(safe-area-inset-bottom));
  border-radius: 28rpx 28rpx 0 0;
  background: #fff;
}

.sheet-title {
  color: #111;
  font-size: 34rpx;
  font-weight: 800;
}

.sheet-input {
  height: 84rpx;
  margin-top: 24rpx;
  padding: 0 22rpx;
  border-radius: 20rpx;
  color: #111;
  font-size: 30rpx;
  background: #f5f5f5;
}

.placeholder {
  color: #aaa;
}

.select-head {
  margin-top: 24rpx;
}

.select-title {
  color: #333;
  font-size: 26rpx;
  font-weight: 700;
}

.friend-picker {
  height: 360rpx;
  margin-top: 14rpx;
  border-radius: 20rpx;
  background: #f7f7f7;
}

.friend-row {
  min-height: 96rpx;
  padding: 12rpx 18rpx;
  border-bottom: 1rpx solid #ececec;
}

.friend-name {
  flex: 1;
  min-width: 0;
  color: #111;
  font-size: 28rpx;
  overflow: hidden;
  white-space: nowrap;
  text-overflow: ellipsis;
}

.check {
  width: 42rpx;
  height: 42rpx;
  border-radius: 50%;
  color: transparent;
  text-align: center;
  line-height: 42rpx;
  background: #e6e6e6;
}

.check.active {
  color: #fff;
  background: #12a8f4;
}

.sheet-desc {
  margin-top: 16rpx;
  color: #888;
  font-size: 24rpx;
  line-height: 36rpx;
}

.sheet-actions {
  margin-top: 28rpx;
}

.sheet-btn {
  flex: 1;
}

.sheet-btn + .sheet-btn {
  margin-left: 18rpx;
}
</style>
