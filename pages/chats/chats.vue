<template>
  <view class="chat-list-page">
    <view class="top-bar">
      <view class="user-area" @tap="goProfile">
        <image class="my-avatar" :src="user.avatar" mode="aspectFill"></image>
        <view class="user-copy">
          <text class="nickname">{{ user.nickname }}</text>
          <view class="online-row">
            <view class="green-dot"></view>
            <text class="online-text">{{ user.onlineStatus === 'online' ? '在线' : '离线' }}</text>
            <text class="arrow">›</text>
          </view>
        </view>
      </view>
      <text class="plus" @tap="openAddFriend">＋</text>
    </view>

    <view class="search-box">
      <text class="search-icon">⌕</text>
      <input v-model="keyword" class="search-input" placeholder="搜索" placeholder-class="search-placeholder" />
    </view>

    <scroll-view scroll-y class="conversation-scroll">
      <view
        v-for="item in filteredConversations"
        :key="item.id"
        class="conversation-item"
        @tap="openChat(item)"
      >
        <view class="avatar-wrap">
          <image class="conversation-avatar" :src="item.avatar" mode="aspectFill"></image>
          <view v-if="item.unread" class="badge">{{ formatUnread(item.unread) }}</view>
        </view>
        <view class="conversation-main">
          <view class="conversation-head">
            <text class="conversation-name">{{ item.name }}</text>
            <text class="conversation-time">{{ item.time }}</text>
          </view>
          <view class="conversation-foot">
            <text class="conversation-preview">{{ item.preview }}</text>
            <text v-if="item.muted" class="mute">♧</text>
          </view>
        </view>
      </view>
      <view v-if="filteredConversations.length === 0" class="empty-text">暂无会话</view>
    </scroll-view>
  </view>
</template>

<script>
import { listConversationsApi } from '../../api/conversations.js'
import { getCurrentUserApi } from '../../api/user.js'
import { getUser, setUser } from '../../utils/auth-store.js'
import { addSocketMessageListener, connectChatSocket } from '../../utils/socket.js'

export default {
  data() {
    return {
      keyword: '',
      user: {
        nickname: '',
        avatar: '',
        onlineStatus: 'offline'
      },
      active: false,
      socketUnsubscribe: null,
      conversations: []
    }
  },
  onShow() {
    this.active = true
    this.bindSocketMessage()
    this.connectSocket()
    this.loadCurrentUser()
    this.loadConversations()
  },
  onHide() {
    this.active = false
  },
  onUnload() {
    this.active = false
    if (this.socketUnsubscribe) {
      this.socketUnsubscribe()
      this.socketUnsubscribe = null
    }
  },
  computed: {
    filteredConversations() {
      const key = this.keyword.trim()
      if (!key) return this.conversations
      return this.conversations.filter(item => item.name.includes(key) || item.preview.includes(key))
    }
  },
  methods: {
    async loadCurrentUser() {
      const cachedUser = getUser()
      if (cachedUser) {
        this.user = this.formatUser(cachedUser)
      }
      try {
        const user = await getCurrentUserApi()
        setUser(user)
        this.user = this.formatUser(user)
      } catch (error) {
        if (!cachedUser) {
          this.user = this.formatUser({})
        }
      }
    },
    async loadConversations() {
      try {
        const list = await listConversationsApi()
        this.conversations = (list || []).map(this.formatConversation)
        this.updateUnreadRedDot()
      } catch (error) {
        uni.showToast({ title: error.message || '会话加载失败', icon: 'none' })
      }
    },
    async connectSocket() {
      try {
        await connectChatSocket()
      } catch (error) {
      }
    },
    bindSocketMessage() {
      if (this.socketUnsubscribe) return
      this.socketUnsubscribe = addSocketMessageListener((payload) => {
        if (!this.active || !payload) return
        if (payload.type === 'message:receive' || payload.type === 'message:offline' || payload.type === 'message:sent') {
          this.loadConversations()
        }
      })
    },
    updateUnreadRedDot() {
      const totalUnread = this.conversations.reduce((sum, item) => sum + (Number(item.unread) || 0), 0)
      if (totalUnread > 0 && typeof uni.setTabBarBadge === 'function') {
        uni.setTabBarBadge({ index: 0, text: this.formatUnread(totalUnread) })
        return
      }
      if (totalUnread > 0 && typeof uni.showTabBarRedDot === 'function') {
        uni.showTabBarRedDot({ index: 0 })
        return
      }
      if (typeof uni.removeTabBarBadge === 'function') {
        uni.removeTabBarBadge({ index: 0 })
      }
      if (typeof uni.hideTabBarRedDot === 'function') {
        uni.hideTabBarRedDot({ index: 0 })
      }
    },
    formatUnread(value) {
      const count = Number(value) || 0
      return count > 99 ? '99+' : String(count)
    },
    formatUser(user) {
      const nickname = user.nickname || user.account || '未登录用户'
      return {
        nickname,
        avatar: user.avatarUrl || `https://dummyimage.com/120x120/f1f1f1/222&text=${encodeURIComponent(nickname.slice(0, 1))}`,
        onlineStatus: user.onlineStatus || 'offline'
      }
    },
    formatConversation(item) {
      const name = item.title || '未知会话'
      return {
        id: item.id,
        type: item.type || 'private',
        receiverId: item.receiverId,
        owner: !!item.owner,
        name,
        groupTitle: item.groupTitle || name,
        groupRemark: item.groupRemark || '',
        memberNickname: item.memberNickname || '',
        preview: item.lastMessagePreview || '暂无消息',
        time: this.formatTime(item.lastMessageAt),
        avatar: item.avatarUrl || `https://dummyimage.com/120x120/12a8f4/ffffff&text=${encodeURIComponent(name.slice(0, 1))}`,
        unread: item.unreadCount || 0,
        muted: item.muted
      }
    },
    formatTime(value) {
      if (!value) return ''
      const date = new Date(value)
      if (Number.isNaN(date.getTime())) return ''
      const now = new Date()
      const sameDay = date.toDateString() === now.toDateString()
      if (sameDay) {
        return `${String(date.getHours()).padStart(2, '0')}:${String(date.getMinutes()).padStart(2, '0')}`
      }
      return `${date.getMonth() + 1}/${date.getDate()}`
    },
    goProfile() {
      uni.switchTab({ url: '/pages/profile/profile' })
    },
    openAddFriend() {
      uni.navigateTo({ url: '/pages/add-friend/add-friend' })
    },
    openChat(item) {
      const params = [
        `conversationId=${item.id}`,
        item.receiverId ? `receiverId=${item.receiverId}` : '',
        `type=${encodeURIComponent(item.type || 'private')}`,
        `name=${encodeURIComponent(item.name)}`,
        item.type === 'group' ? `groupTitle=${encodeURIComponent(item.groupTitle || item.name)}` : '',
        item.type === 'group' ? `groupRemark=${encodeURIComponent(item.groupRemark || '')}` : '',
        item.type === 'group' ? `memberNickname=${encodeURIComponent(item.memberNickname || '')}` : '',
        `avatar=${encodeURIComponent(item.avatar)}`,
        item.type === 'group' ? `owner=${item.owner ? '1' : '0'}` : ''
      ].filter(Boolean).join('&')
      uni.navigateTo({ url: `/pages/chat/chat?${params}` })
    }
  }
}
</script>

<style scoped>
.chat-list-page {
  min-height: 100vh;
  background: #f3f3f3;
  padding-bottom: 30rpx;
}

.top-bar {
  display: flex;
  align-items: center;
  justify-content: space-between;
  padding: 92rpx 34rpx 24rpx;
  background: #fff;
}

.user-area {
  display: flex;
  align-items: center;
  min-width: 0;
}

.my-avatar {
  width: 92rpx;
  height: 92rpx;
  border-radius: 50%;
  background: #eee;
}

.user-copy {
  margin-left: 22rpx;
  min-width: 0;
}

.nickname {
  display: block;
  max-width: 470rpx;
  color: #111;
  font-size: 38rpx;
  font-weight: 500;
  overflow: hidden;
  white-space: nowrap;
  text-overflow: ellipsis;
}

.online-row {
  display: flex;
  align-items: center;
  margin-top: 6rpx;
}

.green-dot {
  width: 20rpx;
  height: 20rpx;
  border-radius: 50%;
  background: #3ed47d;
  margin-right: 10rpx;
}

.online-text,
.arrow {
  color: #333;
  font-size: 28rpx;
}

.arrow {
  margin-left: 6rpx;
  color: #999;
}

.plus {
  width: 74rpx;
  height: 74rpx;
  line-height: 70rpx;
  color: #111;
  font-size: 64rpx;
  text-align: center;
  font-weight: 200;
}

.search-box {
  display: flex;
  align-items: center;
  height: 90rpx;
  margin: 28rpx 32rpx 34rpx;
  padding: 0 30rpx;
  border-radius: 28rpx;
  background: #fff;
}

.search-icon {
  color: #8d8d8d;
  font-size: 48rpx;
  line-height: 48rpx;
  margin-right: 18rpx;
}

.search-input {
  flex: 1;
  height: 90rpx;
  color: #222;
  font-size: 34rpx;
}

.search-placeholder {
  color: #8d8d8d;
  font-size: 34rpx;
}

.device-card {
  display: flex;
  align-items: center;
  height: 88rpx;
  margin: 0 32rpx 26rpx;
  color: #8c8c8c;
}

.device-icon {
  width: 110rpx;
  text-align: center;
  font-size: 44rpx;
}

.device-text {
  flex: 1;
  font-size: 32rpx;
}

.device-arrow {
  font-size: 56rpx;
  color: #999;
}

.conversation-scroll {
  height: calc(100vh - 360rpx);
}

.conversation-item {
  display: flex;
  align-items: center;
  padding: 18rpx 32rpx;
  background: #f3f3f3;
}

.avatar-wrap {
  position: relative;
  width: 108rpx;
  height: 108rpx;
  margin-right: 28rpx;
  flex-shrink: 0;
}

.conversation-avatar {
  width: 108rpx;
  height: 108rpx;
  border-radius: 50%;
  background: #ddd;
}

.badge {
  position: absolute;
  right: -8rpx;
  top: -6rpx;
  min-width: 34rpx;
  height: 34rpx;
  padding: 0 8rpx;
  border: 4rpx solid #f3f3f3;
  border-radius: 20rpx;
  box-sizing: border-box;
  color: #fff;
  text-align: center;
  line-height: 26rpx;
  font-size: 20rpx;
  font-weight: 700;
  background: #ff4d4f;
}

.conversation-main {
  flex: 1;
  min-width: 0;
  padding: 6rpx 0;
}

.conversation-head,
.conversation-foot {
  display: flex;
  align-items: center;
  min-width: 0;
}

.conversation-name {
  flex: 1;
  min-width: 0;
  color: #111;
  font-size: 36rpx;
  overflow: hidden;
  white-space: nowrap;
  text-overflow: ellipsis;
}

.conversation-time {
  margin-left: 20rpx;
  color: #b3b3b3;
  font-size: 26rpx;
}

.conversation-foot {
  margin-top: 10rpx;
}

.conversation-preview {
  flex: 1;
  min-width: 0;
  color: #8b8b8b;
  font-size: 30rpx;
  overflow: hidden;
  white-space: nowrap;
  text-overflow: ellipsis;
}

.mute {
  margin-left: 18rpx;
  color: #c8c8c8;
  font-size: 28rpx;
}

.empty-text {
  padding: 80rpx 24rpx;
  color: #999;
  text-align: center;
  font-size: 28rpx;
}
</style>
