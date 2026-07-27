<template>
  <view class="chat-page">
    <scroll-view scroll-y class="message-list" :scroll-into-view="lastId">
      <view class="history-tip">{{ socketReady ? '实时聊天已连接' : '正在连接聊天服务' }}</view>
      <view v-if="chatType === 'group'" class="group-tools">
        <image class="group-tools-avatar" :src="peer.avatar" mode="aspectFill"></image>
        <text class="group-tools-name">{{ peer.name }}</text>
        <button class="group-tools-btn" @tap="showGroupSettings">群设置</button>
      </view>
      <view
        v-for="message in messages"
        :key="message.localKey"
        :id="`msg-${message.localKey}`"
        class="message-row"
        :class="{ mine: message.mine }"
      >
        <image class="avatar" :src="message.avatar" mode="aspectFill"></image>
        <view class="message-main">
          <text class="sender">{{ message.sender }}</text>
          <view v-if="message.type === 'text'" class="bubble text-bubble">
            <text>{{ message.content }}</text>
          </view>
          <image v-else-if="message.type === 'image'" class="image-message" :src="message.url" mode="aspectFill" @tap="previewImage(message.url)"></image>
          <video v-else-if="message.type === 'video'" class="video-message" :src="message.url" controls object-fit="cover"></video>
          <view v-else class="file-message" @tap="openFile(message)">
            <text class="file-icon">FILE</text>
            <view class="file-main">
              <text class="file-name">{{ message.content }}</text>
              <text class="file-size">{{ message.sizeLabel }}</text>
            </view>
          </view>
          <text class="msg-time">{{ message.time }}</text>
        </view>
      </view>
      <view v-if="!loading && messages.length === 0" class="empty-text">暂无聊天记录</view>
    </scroll-view>

    <view class="input-bar">
      <text class="tool" @tap="chooseAttachment">+</text>
      <input v-model="draft" class="chat-input" confirm-type="send" placeholder="发送消息" placeholder-class="placeholder" @confirm="sendText" />
      <button class="send-btn" :disabled="sending" :loading="sending" @tap="sendText">发送</button>
    </view>

    <view v-if="groupSettingsVisible" class="sheet-mask" @tap="hideGroupSettings">
      <view class="sheet" @tap.stop>
        <text class="sheet-title">{{ isGroupOwner ? '群管理' : '邀请好友' }}</text>
        <view v-if="isGroupOwner" class="group-profile">
          <image class="group-profile-avatar" :src="peer.avatar" mode="aspectFill" @tap="changeGroupAvatar"></image>
          <view class="group-profile-main">
            <text class="group-profile-name">{{ peer.name }}</text>
            <text class="group-profile-tip">点击头像可更换群头像</text>
          </view>
        </view>
        <view v-if="isGroupOwner" class="group-name-edit">
          <text class="field-label">群名称</text>
          <view class="group-name-row">
            <input v-model="groupDraftName" class="group-name-input" placeholder="输入群名称" placeholder-class="placeholder" />
            <button class="rename-btn" :loading="groupSaving" :disabled="groupSaving" @tap="saveGroupName">保存</button>
          </view>
        </view>
        <view class="group-name-edit">
          <text class="field-label">群备注</text>
          <view class="group-name-row">
            <input v-model="groupRemarkDraft" class="group-name-input" placeholder="仅自己可见" placeholder-class="placeholder" />
          </view>
        </view>
        <view class="group-name-edit">
          <text class="field-label">我在本群的昵称</text>
          <view class="group-name-row">
            <input v-model="groupMemberNicknameDraft" class="group-name-input" placeholder="发送消息时显示" placeholder-class="placeholder" />
            <button class="rename-btn" :loading="groupSaving" :disabled="groupSaving" @tap="saveGroupMemberProfile">保存</button>
          </view>
        </view>
        <view class="select-head">
          <text class="select-title">继续邀请好友</text>
          <text class="select-count">已选 {{ selectedInviteIds.length }}</text>
        </view>
        <scroll-view scroll-y class="friend-picker">
          <view v-for="friend in groupFriends" :key="friend.id" class="friend-row" @tap="toggleInviteFriend(friend.id)">
            <image class="friend-avatar" :src="friend.avatar" mode="aspectFill"></image>
            <text class="friend-name">{{ friend.name }}</text>
            <text class="check" :class="{ active: selectedInviteIds.includes(friend.id) }">✓</text>
          </view>
          <view v-if="groupFriends.length === 0" class="friend-empty">暂无好友可邀请</view>
        </scroll-view>
        <view class="sheet-actions">
          <button class="sheet-btn ghost" @tap="hideGroupSettings">关闭</button>
          <button class="sheet-btn" :loading="groupSaving" :disabled="groupSaving" @tap="inviteSelectedFriends">发送邀请</button>
        </view>
      </view>
    </view>
  </view>
</template>

<script>
import { inviteGroupMembersApi, updateGroupConversationApi, updateGroupMemberProfileApi } from '../../api/conversations.js'
import { listFriendsApi } from '../../api/friends.js'
import { getMessageHistoryApi, markMessageReadApi } from '../../api/messages.js'
import { uploadFileApi, uploadImageApi } from '../../api/upload.js'
import { getUser } from '../../utils/auth-store.js'
import { addSocketMessageListener, closeChatSocket, connectChatSocket, sendSocketMessage } from '../../utils/socket.js'

export default {
  data() {
    return {
      alive: false,
      draft: '',
      lastId: '',
      loading: false,
      sending: false,
      socketReady: false,
      groupSettingsVisible: false,
      groupSaving: false,
      isGroupOwner: false,
      groupDraftName: '',
      groupTitle: '',
      groupRemarkDraft: '',
      groupMemberNicknameDraft: '',
      conversationId: null,
      receiverId: null,
      chatType: 'private',
      myUserId: null,
      myName: '我',
      myAvatar: 'https://dummyimage.com/100x100/f1f1f1/222&text=Me',
      peer: {
        name: '',
        avatar: ''
      },
      socketUnsubscribe: null,
      groupFriends: [],
      selectedInviteIds: [],
      messages: []
    }
  },
  onLoad(query) {
    this.alive = true
    this.receiverId = query.receiverId ? Number(query.receiverId) : null
    this.conversationId = query.conversationId ? Number(query.conversationId) : null
    this.chatType = query.type === 'group' ? 'group' : 'private'
    this.isGroupOwner = query.owner === '1'
    this.peer.name = query.name ? decodeURIComponent(query.name) : (this.chatType === 'group' ? '群聊' : '好友')
    this.groupTitle = query.groupTitle ? decodeURIComponent(query.groupTitle) : this.peer.name
    this.groupRemarkDraft = query.groupRemark ? decodeURIComponent(query.groupRemark) : ''
    this.groupMemberNicknameDraft = query.memberNickname ? decodeURIComponent(query.memberNickname) : ''
    this.peer.avatar = query.avatar ? decodeURIComponent(query.avatar) : this.defaultAvatar(this.peer.name, '12a8f4')

    const user = getUser() || {}
    this.myUserId = user.id
    this.myName = user.nickname || user.account || '我'
    this.myAvatar = user.avatarUrl || this.defaultAvatar(this.myName, 'f1f1f1', '222')
    uni.setNavigationBarTitle({ title: this.peer.name })
    this.initChat()
  },
  onUnload() {
    this.alive = false
    if (this.socketUnsubscribe) {
      this.socketUnsubscribe()
      this.socketUnsubscribe = null
    }
    closeChatSocket()
  },
  methods: {
    async initChat() {
      await this.loadHistory()
      this.bindSocketMessage()
      try {
        await connectChatSocket()
        this.socketReady = true
      } catch (error) {
        uni.showToast({ title: error.message || '聊天连接失败', icon: 'none' })
      }
    },
    async loadHistory() {
      if (!this.receiverId && !this.conversationId) {
        uni.showToast({ title: '缺少聊天对象', icon: 'none' })
        return
      }
      this.loading = true
      try {
        const data = await getMessageHistoryApi({
          friendId: this.chatType === 'private' ? this.receiverId : undefined,
          conversationId: this.conversationId,
          page: 1,
          pageSize: 100
        })
        this.conversationId = data.conversationId
        this.messages = (data.list || []).map(this.formatMessage)
        if (this.conversationId) {
          await markMessageReadApi(this.conversationId)
        }
        this.scrollBottom()
      } catch (error) {
        uni.showToast({ title: error.message || '聊天记录加载失败', icon: 'none' })
      } finally {
        this.loading = false
      }
    },
    bindSocketMessage() {
      if (this.socketUnsubscribe) return
      this.socketUnsubscribe = addSocketMessageListener((payload) => {
        if (!this.alive) return
        if (payload.type === 'message:sent' || payload.type === 'message:receive') {
          this.appendSocketMessage(payload.data)
          return
        }
        if (payload.type === 'message:offline') {
          const list = payload.data && payload.data.list ? payload.data.list : []
          list.forEach(item => this.appendSocketMessage(item))
          return
        }
        if (payload.type === 'error') {
          uni.showToast({ title: (payload.data && payload.data.message) || '消息发送失败', icon: 'none' })
        }
      })
    },
    appendSocketMessage(message) {
      if (!message) return
      const sameConversation = this.conversationId && message.conversationId === this.conversationId
      const samePrivatePeer = this.chatType === 'private' && (message.senderId === this.receiverId || message.receiverId === this.receiverId)
      if (!sameConversation && !samePrivatePeer) return
      if (message.id && this.messages.some(item => item.id === message.id)) return
      this.conversationId = message.conversationId || this.conversationId
      this.messages.push(this.formatMessage(message))
      this.scrollBottom()
      if (message.senderId !== this.myUserId && this.conversationId) {
        markMessageReadApi(this.conversationId)
      }
    },
    async sendText() {
      const content = this.draft.trim()
      if (!content) return
      await this.sendMessage({
        messageType: 'text',
        content
      })
    },
    async sendMessage(payload) {
      if (this.chatType === 'private' && !this.receiverId) {
        uni.showToast({ title: '缺少接收方', icon: 'none' })
        return false
      }
      if (this.chatType === 'group' && !this.conversationId) {
        uni.showToast({ title: '缺少群会话', icon: 'none' })
        return false
      }
      this.sending = true
      try {
        await sendSocketMessage({
          type: 'message:send',
          data: {
            conversationId: this.conversationId,
            receiverId: this.chatType === 'private' ? this.receiverId : null,
            ...payload
          }
        })
        if (payload.messageType === 'text') {
          this.draft = ''
        }
        return true
      } catch (error) {
        uni.showToast({ title: error.message || '发送失败', icon: 'none' })
        return false
      } finally {
        this.sending = false
      }
    },
    chooseAttachment() {
      uni.showActionSheet({
        itemList: ['图片', '视频', '文件'],
        success: ({ tapIndex }) => {
          if (tapIndex === 0) {
            this.chooseImage()
          } else if (tapIndex === 1) {
            this.chooseVideo()
          } else if (tapIndex === 2) {
            this.chooseFile()
          }
        }
      })
    },
    chooseImage() {
      uni.chooseImage({
        count: 1,
        sizeType: ['compressed'],
        sourceType: ['album', 'camera'],
        success: async ({ tempFilePaths, tempFiles }) => {
          const filePath = tempFilePaths && tempFilePaths[0]
          if (!filePath) return
          const file = tempFiles && tempFiles[0] ? tempFiles[0] : {}
          await this.uploadAndSendAttachment(filePath, 'image', file)
        }
      })
    },
    chooseVideo() {
      uni.chooseVideo({
        sourceType: ['album', 'camera'],
        compressed: true,
        success: async (file) => {
          const filePath = file.tempFilePath
          if (!filePath) return
          await this.uploadAndSendAttachment(filePath, 'video', file)
        }
      })
    },
    chooseFile() {
      const choose = uni.chooseFile || uni.chooseMessageFile
      if (!choose) {
        uni.showToast({ title: '当前暂不支持选择文件', icon: 'none' })
        return
      }
      choose({
        count: 1,
        type: 'all',
        success: async (result) => {
          const file = result.tempFiles && result.tempFiles[0] ? result.tempFiles[0] : {}
          const filePath = file.path || file.tempFilePath || (result.tempFilePaths && result.tempFilePaths[0])
          if (!filePath) return
          await this.uploadAndSendAttachment(filePath, 'file', file)
        }
      })
    },
    async uploadAndSendAttachment(filePath, messageType, file = {}) {
      uni.showLoading({ title: '上传中' })
      try {
        const uploaded = messageType === 'image'
          ? await uploadImageApi(filePath)
          : await uploadFileApi(filePath, messageType)
        const fileName = uploaded.originalFilename || file.name || this.fileNameFromPath(filePath)
        await this.sendMessage({
          messageType,
          mediaUrl: uploaded.url,
          content: messageType === 'image' ? '' : fileName,
          mediaSize: this.normalizeMediaSize(uploaded.size || file.size)
        })
      } catch (error) {
        uni.showToast({ title: error.message || '附件发送失败', icon: 'none' })
      } finally {
        uni.hideLoading()
      }
    },
    previewImage(url) {
      uni.previewImage({
        urls: [url],
        current: url
      })
    },
    openFile(message) {
      if (!message || !message.url) return
      uni.showLoading({ title: '打开中' })
      uni.downloadFile({
        url: message.url,
        success: (result) => {
          if (result.statusCode !== 200) {
            uni.showToast({ title: '文件下载失败', icon: 'none' })
            return
          }
          uni.openDocument({
            filePath: result.tempFilePath,
            showMenu: true,
            fail: () => uni.showToast({ title: '当前文件无法预览', icon: 'none' })
          })
        },
        fail: () => uni.showToast({ title: '文件下载失败', icon: 'none' }),
        complete: () => uni.hideLoading()
      })
    },
    formatMessage(message) {
      const mine = message.senderId === this.myUserId
      const localKey = message.id || `${Date.now()}-${Math.random()}`
      const type = message.messageType || 'text'
      const senderName = mine ? '我' : (message.senderName || (this.chatType === 'group' ? `用户${message.senderId || ''}` : this.peer.name))
      const avatar = mine
        ? this.myAvatar
        : (message.senderAvatarUrl || (this.chatType === 'group' ? this.defaultAvatar(senderName, '60a5fa') : this.peer.avatar))
      return {
        id: message.id,
        localKey,
        mine,
        sender: senderName,
        avatar,
        type,
        content: type === 'text' ? (message.content || '') : (message.content || this.defaultAttachmentName(type)),
        url: message.mediaUrl || '',
        sizeLabel: this.formatFileSize(message.mediaSize),
        time: this.formatTime(message.sentAt)
      }
    },
    defaultAttachmentName(type) {
      if (type === 'video') return '视频'
      if (type === 'image') return '图片'
      return '文件'
    },
    fileNameFromPath(filePath) {
      if (!filePath) return '文件'
      const normalized = String(filePath).split('?')[0].replace(/\\/g, '/')
      return decodeURIComponent(normalized.substring(normalized.lastIndexOf('/') + 1) || '文件')
    },
    normalizeMediaSize(size) {
      const value = Number(size)
      if (!Number.isFinite(value) || value <= 0) return undefined
      return Math.min(Math.round(value), 2147483647)
    },
    formatFileSize(size) {
      const value = Number(size)
      if (!Number.isFinite(value) || value <= 0) return ''
      if (value < 1024) return `${value}B`
      if (value < 1024 * 1024) return `${(value / 1024).toFixed(1)}KB`
      return `${(value / 1024 / 1024).toFixed(1)}MB`
    },
    defaultAvatar(text, bg = '12a8f4', color = 'fff') {
      return `https://dummyimage.com/100x100/${bg}/${color}&text=${encodeURIComponent((text || 'U').slice(0, 1))}`
    },
    formatTime(value) {
      if (!value) return ''
      const date = new Date(value)
      if (Number.isNaN(date.getTime())) return ''
      const h = String(date.getHours()).padStart(2, '0')
      const m = String(date.getMinutes()).padStart(2, '0')
      return `${h}:${m}`
    },
    scrollBottom() {
      this.$nextTick(() => {
        const last = this.messages[this.messages.length - 1]
        this.lastId = last ? `msg-${last.localKey}` : ''
      })
    },
    async showGroupSettings() {
      if (this.chatType !== 'group') return
      this.groupSettingsVisible = true
      this.selectedInviteIds = []
      this.groupDraftName = this.groupTitle || this.peer.name
      try {
        const list = await listFriendsApi()
        this.groupFriends = (list || []).map(this.formatFriend)
      } catch (error) {
        uni.showToast({ title: error.message || '好友加载失败', icon: 'none' })
      }
    },
    hideGroupSettings() {
      if (this.groupSaving) return
      this.groupSettingsVisible = false
    },
    toggleInviteFriend(friendId) {
      if (this.selectedInviteIds.includes(friendId)) {
        this.selectedInviteIds = this.selectedInviteIds.filter(id => id !== friendId)
        return
      }
      this.selectedInviteIds.push(friendId)
    },
    async inviteSelectedFriends() {
      if (!this.selectedInviteIds.length) {
        uni.showToast({ title: '请选择好友', icon: 'none' })
        return
      }
      this.groupSaving = true
      try {
        await inviteGroupMembersApi(this.conversationId, this.selectedInviteIds)
        this.selectedInviteIds = []
        uni.showToast({ title: this.isGroupOwner ? '邀请已发送' : '已发送，待好友和群主确认', icon: 'success' })
      } catch (error) {
        uni.showToast({ title: error.message || '邀请失败', icon: 'none' })
      } finally {
        this.groupSaving = false
      }
    },
    async saveGroupName() {
      if (!this.isGroupOwner) return
      const title = this.groupDraftName.trim()
      if (!title) {
        uni.showToast({ title: '请输入群名称', icon: 'none' })
        return
      }
      this.groupSaving = true
      try {
        const group = await updateGroupConversationApi(this.conversationId, { title })
        this.groupTitle = group.groupTitle || title
        this.peer.name = group.title || this.groupRemarkDraft || this.groupTitle
        this.groupDraftName = this.groupTitle
        uni.setNavigationBarTitle({ title: this.peer.name })
        uni.showToast({ title: '群名已更新', icon: 'success' })
      } catch (error) {
        uni.showToast({ title: error.message || '保存失败', icon: 'none' })
      } finally {
        this.groupSaving = false
      }
    },
    async saveGroupMemberProfile() {
      if (this.chatType !== 'group') return
      this.groupSaving = true
      try {
        const group = await updateGroupMemberProfileApi(this.conversationId, {
          groupRemark: this.groupRemarkDraft.trim(),
          memberNickname: this.groupMemberNicknameDraft.trim()
        })
        this.groupRemarkDraft = group.groupRemark || ''
        this.groupMemberNicknameDraft = group.memberNickname || ''
        this.groupTitle = group.groupTitle || this.groupTitle
        this.peer.name = group.title || this.groupTitle || this.peer.name
        this.myName = this.groupMemberNicknameDraft || this.myName
        uni.setNavigationBarTitle({ title: this.peer.name })
        uni.showToast({ title: '群设置已更新', icon: 'success' })
      } catch (error) {
        uni.showToast({ title: error.message || '保存失败', icon: 'none' })
      } finally {
        this.groupSaving = false
      }
    },
    changeGroupAvatar() {
      if (!this.isGroupOwner) return
      uni.chooseImage({
        count: 1,
        sizeType: ['compressed'],
        sourceType: ['album', 'camera'],
        success: async ({ tempFilePaths }) => {
          const filePath = tempFilePaths && tempFilePaths[0]
          if (!filePath) return
          this.groupSaving = true
          uni.showLoading({ title: '上传中' })
          try {
            const uploaded = await uploadImageApi(filePath)
            const group = await updateGroupConversationApi(this.conversationId, {
              avatarUrl: uploaded.url
            })
            this.peer.avatar = group.avatarUrl || uploaded.url
            uni.showToast({ title: '群头像已更新', icon: 'success' })
          } catch (error) {
            uni.showToast({ title: error.message || '更新失败', icon: 'none' })
          } finally {
            this.groupSaving = false
            uni.hideLoading()
          }
        }
      })
    },
    formatFriend(item) {
      const name = item.remark || item.nickname || item.account || '好友'
      return {
        id: item.id,
        name,
        avatar: item.avatarUrl || `https://dummyimage.com/100x100/12a8f4/fff&text=${encodeURIComponent(name.slice(0, 1))}`
      }
    }
  }
}
</script>

<style scoped>
.chat-page {
  min-height: 100vh;
  background: #f1f1f1;
}

.message-list {
  box-sizing: border-box;
  height: calc(100vh - 122rpx);
  padding: 22rpx 24rpx 34rpx;
}

.history-tip {
  width: 320rpx;
  margin: 10rpx auto 28rpx;
  padding: 12rpx 18rpx;
  border-radius: 20rpx;
  color: #888;
  text-align: center;
  font-size: 22rpx;
  background: rgba(255, 255, 255, .78);
}

.group-tools {
  display: flex;
  align-items: center;
  min-height: 92rpx;
  padding: 14rpx 18rpx;
  margin-bottom: 24rpx;
  border-radius: 20rpx;
  background: rgba(255, 255, 255, .86);
}

.group-tools-avatar {
  width: 60rpx;
  height: 60rpx;
  border-radius: 16rpx;
  margin-right: 16rpx;
}

.group-tools-name {
  flex: 1;
  min-width: 0;
  color: #222;
  font-size: 28rpx;
  font-weight: 700;
  overflow: hidden;
  white-space: nowrap;
  text-overflow: ellipsis;
}

.group-tools-btn {
  width: 126rpx;
  height: 58rpx;
  line-height: 58rpx;
  margin: 0;
  border-radius: 16rpx;
  color: #fff;
  font-size: 24rpx;
  background: #12a8f4;
}

.message-row {
  display: flex;
  align-items: flex-start;
  width: 100%;
  margin-bottom: 30rpx;
}

.message-row.mine {
  flex-direction: row-reverse;
}

.avatar {
  width: 76rpx;
  height: 76rpx;
  border-radius: 16rpx;
  flex-shrink: 0;
  background: #ddd;
}

.message-main {
  max-width: 520rpx;
  margin-left: 18rpx;
  min-width: 0;
}

.mine .message-main {
  margin-left: 0;
  margin-right: 18rpx;
  display: flex;
  flex-direction: column;
  align-items: flex-end;
}

.sender,
.msg-time {
  display: block;
  color: #999;
  font-size: 22rpx;
}

.sender {
  margin-bottom: 8rpx;
}

.msg-time {
  margin-top: 8rpx;
}

.bubble {
  box-sizing: border-box;
  max-width: 520rpx;
  padding: 18rpx 24rpx;
  border-radius: 8rpx 24rpx 24rpx 24rpx;
  color: #111;
  font-size: 30rpx;
  line-height: 44rpx;
  word-break: break-word;
  background: #fff;
}

.mine .bubble {
  border-radius: 24rpx 8rpx 24rpx 24rpx;
  background: #9eea6a;
}

.image-message {
  width: 360rpx;
  height: 240rpx;
  border-radius: 18rpx;
  background: #ddd;
}

.video-message {
  width: 420rpx;
  height: 260rpx;
  border-radius: 18rpx;
  overflow: hidden;
  background: #111;
}

.file-message {
  box-sizing: border-box;
  display: flex;
  align-items: center;
  width: 420rpx;
  min-height: 112rpx;
  padding: 18rpx;
  border-radius: 18rpx;
  background: #fff;
}

.mine .file-message {
  background: #9eea6a;
}

.file-icon {
  width: 78rpx;
  height: 78rpx;
  line-height: 78rpx;
  margin-right: 18rpx;
  border-radius: 10rpx;
  color: #fff;
  text-align: center;
  font-size: 20rpx;
  font-weight: 700;
  background: #12a8f4;
  flex-shrink: 0;
}

.file-main {
  flex: 1;
  min-width: 0;
}

.file-name,
.file-size {
  display: block;
}

.file-name {
  color: #111;
  font-size: 28rpx;
  line-height: 36rpx;
  overflow: hidden;
  white-space: nowrap;
  text-overflow: ellipsis;
}

.file-size {
  margin-top: 8rpx;
  color: #777;
  font-size: 22rpx;
}

.empty-text {
  padding: 80rpx 24rpx;
  color: #999;
  text-align: center;
  font-size: 26rpx;
}

.input-bar {
  position: fixed;
  left: 0;
  right: 0;
  bottom: 0;
  box-sizing: border-box;
  display: flex;
  align-items: center;
  height: 122rpx;
  padding: 14rpx 22rpx calc(14rpx + env(safe-area-inset-bottom));
  background: #f7f7f7;
  border-top: 1rpx solid #e2e2e2;
}

.tool {
  width: 68rpx;
  height: 68rpx;
  line-height: 60rpx;
  margin-right: 16rpx;
  border-radius: 50%;
  color: #444;
  text-align: center;
  font-size: 52rpx;
  background: #fff;
  flex-shrink: 0;
}

.chat-input {
  flex: 1;
  min-width: 0;
  height: 76rpx;
  padding: 0 24rpx;
  border-radius: 20rpx;
  color: #111;
  font-size: 30rpx;
  background: #fff;
}

.placeholder {
  color: #aaa;
}

.send-btn {
  width: 116rpx;
  height: 72rpx;
  line-height: 72rpx;
  margin-left: 16rpx;
  border-radius: 20rpx;
  color: #fff;
  font-size: 28rpx;
  background: #12a8f4;
  flex-shrink: 0;
}

.sheet-mask {
  position: fixed;
  left: 0;
  right: 0;
  top: 0;
  bottom: 0;
  z-index: 20;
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

.sheet-title,
.group-profile-name,
.group-profile-tip,
.select-title {
  display: block;
}

.sheet-title {
  color: #111;
  font-size: 34rpx;
  font-weight: 800;
}

.group-profile {
  display: flex;
  align-items: center;
  margin-top: 24rpx;
}

.group-profile-avatar {
  width: 104rpx;
  height: 104rpx;
  border-radius: 24rpx;
  margin-right: 20rpx;
  background: #e8e8e8;
}

.group-profile-main {
  flex: 1;
  min-width: 0;
}

.group-profile-name {
  color: #111;
  font-size: 30rpx;
  font-weight: 700;
}

.group-profile-tip {
  margin-top: 8rpx;
  color: #888;
  font-size: 24rpx;
}

.group-name-edit {
  margin-top: 24rpx;
}

.field-label {
  display: block;
  margin-bottom: 12rpx;
  color: #333;
  font-size: 26rpx;
  font-weight: 700;
}

.group-name-row {
  display: flex;
  align-items: center;
}

.group-name-input {
  flex: 1;
  min-width: 0;
  height: 76rpx;
  padding: 0 20rpx;
  border-radius: 18rpx;
  color: #111;
  font-size: 28rpx;
  background: #f5f5f5;
}

.rename-btn {
  width: 112rpx;
  height: 76rpx;
  line-height: 76rpx;
  margin-left: 14rpx;
  border-radius: 18rpx;
  color: #fff;
  font-size: 26rpx;
  background: #12a8f4;
}

.select-head,
.friend-row,
.sheet-actions {
  display: flex;
  align-items: center;
  justify-content: space-between;
}

.select-head {
  margin-top: 28rpx;
}

.select-title {
  color: #333;
  font-size: 26rpx;
  font-weight: 700;
}

.select-count {
  color: #12a8f4;
  font-size: 24rpx;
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

.friend-avatar {
  width: 72rpx;
  height: 72rpx;
  margin-right: 16rpx;
  border-radius: 18rpx;
  background: #e8e8e8;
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

.friend-empty {
  padding: 70rpx 24rpx;
  color: #999;
  text-align: center;
  font-size: 26rpx;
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

.sheet-actions {
  margin-top: 28rpx;
}

.sheet-btn {
  flex: 1;
  height: 72rpx;
  line-height: 72rpx;
  margin: 0;
  border-radius: 20rpx;
  color: #fff;
  font-size: 28rpx;
  background: #12a8f4;
}

.sheet-btn + .sheet-btn {
  margin-left: 18rpx;
}

.sheet-btn.ghost {
  color: #555;
  background: #f0f0f0;
}
</style>
