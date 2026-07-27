<template>
  <view class="page">
    <view class="search-panel">
      <text class="title">添加好友</text>
      <text class="desc">输入账号、手机号或昵称，查找并添加好友。</text>
      <view class="search-box">
        <input v-model="keyword" class="input" placeholder="例如：chat_demo / 林小夏" placeholder-class="placeholder" />
        <button class="search-btn" :loading="searching" :disabled="searching" @tap="search">搜索</button>
      </view>
    </view>

    <view class="result-card" v-if="result">
      <image class="avatar" :src="result.avatar" mode="aspectFill"></image>
      <view class="result-main">
        <text class="name">{{ result.name }}</text>
        <text class="sign">{{ result.sign }}</text>
        <text class="account">账号：{{ result.account }}</text>
      </view>
      <button class="add-btn" :loading="addingId === result.id" :disabled="!!addingId" @tap="addFriend(result)">添加</button>
    </view>

    <view class="recommend-title">请通过真实账号、手机号或昵称搜索用户</view>
  </view>
</template>

<script>
import { addFriendApi, searchUserApi } from '../../api/friends.js'

export default {
  data() {
    return {
      keyword: '',
      searching: false,
      addingId: null,
      result: null
    }
  },
  methods: {
    async search() {
      const keyword = this.keyword.trim()
      if (!keyword) {
        uni.showToast({ title: '请输入搜索内容', icon: 'none' })
        return
      }

      this.searching = true
      try {
        const data = await searchUserApi(keyword)
        this.result = this.formatUser(data)
      } catch (error) {
        this.result = null
        uni.showToast({ title: error.message || '未找到用户', icon: 'none' })
      } finally {
        this.searching = false
      }
    },
    async addFriend(user) {
      if (!user || !user.id) return
      this.addingId = user.id
      try {
        await addFriendApi(user.id)
        uni.showToast({ title: '申请已发送', icon: 'success' })
        setTimeout(() => {
          uni.navigateBack()
        }, 500)
      } catch (error) {
        uni.showToast({ title: error.message || '添加失败', icon: 'none' })
      } finally {
        this.addingId = null
      }
    },
    formatUser(item) {
      const name = item.nickname || item.account
      return {
        id: item.id,
        name,
        account: item.account || '',
        sign: item.signature || '这个人很神秘，还没有填写签名',
        avatar: item.avatarUrl || `https://dummyimage.com/100x100/12a8f4/fff&text=${encodeURIComponent((name || 'U').slice(0, 1))}`
      }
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

.search-panel {
  padding: 34rpx;
  border-radius: 32rpx;
  background: #fff;
}

.title,
.desc {
  display: block;
}

.title {
  color: #111;
  font-size: 42rpx;
  font-weight: 800;
}

.desc {
  margin-top: 12rpx;
  color: #888;
  font-size: 26rpx;
  line-height: 40rpx;
}

.search-box {
  display: flex;
  align-items: center;
  margin-top: 28rpx;
}

.input {
  flex: 1;
  height: 82rpx;
  padding: 0 22rpx;
  border-radius: 22rpx;
  color: #111;
  font-size: 28rpx;
  background: #f4f4f4;
}

.placeholder {
  color: #aaa;
}

.search-btn,
.add-btn,
.mini-add {
  color: #fff;
  background: #12a8f4;
}

.search-btn {
  width: 126rpx;
  height: 82rpx;
  line-height: 82rpx;
  margin-left: 16rpx;
  border-radius: 22rpx;
  font-size: 28rpx;
}

.result-card,
.recommend-list {
  margin-top: 26rpx;
  border-radius: 30rpx;
  background: #fff;
}

.result-card {
  display: flex;
  align-items: center;
  padding: 26rpx;
}

.avatar,
.small-avatar {
  width: 92rpx;
  height: 92rpx;
  border-radius: 50%;
  margin-right: 20rpx;
}

.result-main,
.recommend-main {
  flex: 1;
  min-width: 0;
}

.name,
.sign,
.account,
.rec-name,
.rec-desc {
  display: block;
}

.name,
.rec-name {
  color: #111;
  font-size: 32rpx;
  font-weight: 700;
}

.sign,
.account,
.rec-desc {
  margin-top: 8rpx;
  color: #888;
  font-size: 24rpx;
  overflow: hidden;
  white-space: nowrap;
  text-overflow: ellipsis;
}

.add-btn {
  width: 104rpx;
  height: 64rpx;
  line-height: 64rpx;
  border-radius: 20rpx;
  font-size: 26rpx;
}

.recommend-title {
  margin: 34rpx 4rpx 16rpx;
  color: #666;
  font-size: 26rpx;
  font-weight: 700;
}

.recommend-list {
  overflow: hidden;
}

.recommend-item {
  display: flex;
  align-items: center;
  padding: 24rpx;
  border-bottom: 1rpx solid #f0f0f0;
}

.mini-add {
  width: 96rpx;
  height: 58rpx;
  line-height: 58rpx;
  border-radius: 18rpx;
  font-size: 24rpx;
}
</style>
