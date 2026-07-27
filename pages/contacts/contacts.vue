<template>
  <view class="page">
    <view class="search-card">
      <text class="search-icon">⌕</text>
      <input v-model="keyword" class="search-input" placeholder="搜索好友 / 账号" placeholder-class="placeholder" />
    </view>

    <view class="quick-row">
      <view class="quick-card" @tap="goAddFriend">
        <view class="quick-icon blue">＋</view>
        <view>
          <text class="quick-title">添加好友</text>
          <text class="quick-desc">通过账号或昵称查找</text>
        </view>
      </view>
      <view class="quick-card">
        <view class="quick-icon green">●</view>
        <view>
          <text class="quick-title">在线好友</text>
          <text class="quick-desc">{{ onlineCount }} 人在线</text>
        </view>
      </view>
    </view>

    <view v-if="requests.length" class="request-panel">
      <view class="request-head">
        <text class="request-title">好友申请</text>
        <text class="request-count">{{ requests.length }} 条待处理</text>
      </view>
      <view v-for="item in requests" :key="item.id" class="request-item">
        <image class="request-avatar" :src="item.avatar" mode="aspectFill"></image>
        <view class="request-main">
          <text class="request-name">{{ item.name }}</text>
          <text class="request-desc">账号：{{ item.account || '-' }}</text>
        </view>
        <button class="request-btn ghost" @tap="rejectRequest(item)">拒绝</button>
        <button class="request-btn" @tap="acceptRequest(item)">同意</button>
      </view>
    </view>

    <view class="section-title">好友列表</view>
    <view class="friend-list">
      <view v-for="friend in filteredFriends" :key="friend.id" class="friend-item" @tap="openChat(friend)">
        <view class="avatar-wrap">
          <image class="friend-avatar" :src="friend.avatar" mode="aspectFill"></image>
          <view class="status" :class="{ offline: !friend.online }"></view>
        </view>
        <view class="friend-main">
          <view class="friend-head">
            <text class="friend-name">{{ friend.name }}</text>
            <text class="friend-state">{{ friend.online ? '在线' : '离线' }}</text>
          </view>
          <text class="friend-sign">{{ friend.sign }}</text>
        </view>
        <text class="delete" @tap.stop="deleteFriend(friend.id)">删除</text>
      </view>
      <view v-if="!loading && filteredFriends.length === 0" class="empty-text">暂无好友</view>
    </view>
  </view>
</template>

<script>
import {
  acceptFriendRequestApi,
  deleteFriendApi,
  listFriendRequestsApi,
  listFriendsApi,
  rejectFriendRequestApi
} from '../../api/friends.js'

export default {
  data() {
    return {
      loading: false,
      keyword: '',
      friends: [],
      requests: []
    }
  },
  onShow() {
    this.loadData()
  },
  computed: {
    onlineCount() {
      return this.friends.filter(item => item.online).length
    },
    filteredFriends() {
      const key = this.keyword.trim().toLowerCase()
      if (!key) return this.friends
      return this.friends.filter(item => {
        return [item.name, item.account, item.sign]
          .some(value => String(value || '').toLowerCase().includes(key))
      })
    }
  },
  methods: {
    async loadData() {
      this.loading = true
      try {
        const [friends, requests] = await Promise.all([
          listFriendsApi(),
          listFriendRequestsApi()
        ])
        this.friends = (friends || []).map(this.formatFriend)
        this.requests = (requests || []).map(this.formatRequest)
      } catch (error) {
        uni.showToast({ title: error.message || '好友加载失败', icon: 'none' })
      } finally {
        this.loading = false
      }
    },
    async fetchFriends() {
      this.loading = true
      try {
        const list = await listFriendsApi()
        this.friends = (list || []).map(this.formatFriend)
      } catch (error) {
        uni.showToast({ title: error.message || '好友加载失败', icon: 'none' })
      } finally {
        this.loading = false
      }
    },
    formatFriend(item) {
      const name = item.remark || item.nickname || item.account
      return {
        id: item.id,
        account: item.account || '',
        name,
        sign: item.signature || '这个人很神秘，还没有填写签名',
        online: item.onlineStatus === 'online',
        avatar: item.avatarUrl || `https://dummyimage.com/100x100/12a8f4/fff&text=${encodeURIComponent((name || 'U').slice(0, 1))}`
      }
    },
    formatRequest(item) {
      const name = item.requesterName || item.requesterAccount || '未知用户'
      return {
        id: item.id,
        requesterId: item.requesterId,
        name,
        account: item.requesterAccount || '',
        avatar: item.requesterAvatarUrl || `https://dummyimage.com/100x100/12a8f4/fff&text=${encodeURIComponent(name.slice(0, 1))}`
      }
    },
    async acceptRequest(item) {
      try {
        await acceptFriendRequestApi(item.id)
        this.requests = this.requests.filter(request => request.id !== item.id)
        await this.fetchFriends()
        uni.showToast({ title: '已同意', icon: 'success' })
      } catch (error) {
        uni.showToast({ title: error.message || '操作失败', icon: 'none' })
      }
    },
    async rejectRequest(item) {
      try {
        await rejectFriendRequestApi(item.id)
        this.requests = this.requests.filter(request => request.id !== item.id)
        uni.showToast({ title: '已拒绝', icon: 'none' })
      } catch (error) {
        uni.showToast({ title: error.message || '操作失败', icon: 'none' })
      }
    },
    goAddFriend() {
      uni.navigateTo({ url: '/pages/add-friend/add-friend' })
    },
    openChat(friend) {
      uni.navigateTo({ url: `/pages/chat/chat?receiverId=${friend.id}&name=${encodeURIComponent(friend.name)}&avatar=${encodeURIComponent(friend.avatar)}` })
    },
    deleteFriend(id) {
      uni.showModal({
        title: '删除好友',
        content: '确定删除该好友吗？',
        success: async ({ confirm }) => {
          if (!confirm) return
          try {
            await deleteFriendApi(id)
            this.friends = this.friends.filter(item => item.id !== id)
            uni.showToast({ title: '已删除好友', icon: 'none' })
          } catch (error) {
            uni.showToast({ title: error.message || '删除失败', icon: 'none' })
          }
        }
      })
    }
  }
}
</script>

<style scoped>
.page {
  min-height: 100vh;
  padding: 24rpx 28rpx;
  background: #f7f7f7;
}

.search-card {
  display: flex;
  align-items: center;
  height: 84rpx;
  padding: 0 26rpx;
  border-radius: 24rpx;
  background: #fff;
}

.search-icon {
  color: #999;
  font-size: 42rpx;
  margin-right: 16rpx;
}

.search-input {
  flex: 1;
  height: 84rpx;
  font-size: 30rpx;
}

.placeholder {
  color: #aaa;
}

.quick-row {
  display: flex;
  gap: 20rpx;
  margin-top: 24rpx;
}

.quick-card {
  flex: 1;
  display: flex;
  align-items: center;
  padding: 24rpx 18rpx;
  border-radius: 28rpx;
  background: #fff;
}

.quick-icon {
  width: 64rpx;
  height: 64rpx;
  line-height: 64rpx;
  border-radius: 20rpx;
  margin-right: 16rpx;
  text-align: center;
  color: #fff;
  font-size: 34rpx;
}

.blue {
  background: #12a8f4;
}

.green {
  background: #35c46f;
}

.quick-title,
.quick-desc {
  display: block;
}

.quick-title {
  color: #111;
  font-size: 28rpx;
  font-weight: 700;
}

.quick-desc {
  margin-top: 6rpx;
  color: #8b8b8b;
  font-size: 22rpx;
}

.section-title {
  margin: 34rpx 4rpx 16rpx;
  color: #666;
  font-size: 26rpx;
  font-weight: 700;
}

.request-panel {
  margin-top: 24rpx;
  padding: 22rpx;
  border-radius: 24rpx;
  background: #fff;
}

.request-head,
.request-item {
  display: flex;
  align-items: center;
}

.request-head {
  justify-content: space-between;
}

.request-title {
  color: #111;
  font-size: 30rpx;
  font-weight: 700;
}

.request-count {
  color: #12a8f4;
  font-size: 24rpx;
}

.request-item {
  padding-top: 20rpx;
}

.request-avatar {
  width: 76rpx;
  height: 76rpx;
  margin-right: 18rpx;
  border-radius: 50%;
  background: #e8e8e8;
}

.request-main {
  flex: 1;
  min-width: 0;
}

.request-name,
.request-desc {
  display: block;
  overflow: hidden;
  white-space: nowrap;
  text-overflow: ellipsis;
}

.request-name {
  color: #111;
  font-size: 28rpx;
  font-weight: 700;
}

.request-desc {
  margin-top: 6rpx;
  color: #888;
  font-size: 23rpx;
}

.request-btn {
  width: 88rpx;
  height: 56rpx;
  line-height: 56rpx;
  margin-left: 10rpx;
  border-radius: 16rpx;
  color: #fff;
  font-size: 24rpx;
  background: #12a8f4;
}

.request-btn.ghost {
  color: #555;
  background: #f0f0f0;
}

.friend-list {
  overflow: hidden;
  border-radius: 28rpx;
  background: #fff;
}

.friend-item {
  display: flex;
  align-items: center;
  padding: 24rpx;
  border-bottom: 1rpx solid #f0f0f0;
}

.avatar-wrap {
  position: relative;
  width: 94rpx;
  height: 94rpx;
  margin-right: 22rpx;
}

.friend-avatar {
  width: 94rpx;
  height: 94rpx;
  border-radius: 50%;
}

.status {
  position: absolute;
  right: 2rpx;
  bottom: 4rpx;
  width: 20rpx;
  height: 20rpx;
  border: 4rpx solid #fff;
  border-radius: 50%;
  background: #35c46f;
}

.status.offline {
  background: #c8c8c8;
}

.friend-main {
  flex: 1;
  min-width: 0;
}

.friend-head {
  display: flex;
  align-items: center;
}

.friend-name {
  color: #111;
  font-size: 32rpx;
  font-weight: 700;
}

.friend-state {
  margin-left: 14rpx;
  color: #999;
  font-size: 24rpx;
}

.friend-sign {
  display: block;
  margin-top: 10rpx;
  color: #8a8a8a;
  font-size: 26rpx;
  overflow: hidden;
  white-space: nowrap;
  text-overflow: ellipsis;
}

.delete {
  margin-left: 18rpx;
  padding: 10rpx 18rpx;
  border-radius: 18rpx;
  color: #ff5b5b;
  font-size: 24rpx;
  background: #fff0f0;
}

.empty-text {
  padding: 46rpx 24rpx;
  color: #999;
  text-align: center;
  font-size: 26rpx;
}
</style>
