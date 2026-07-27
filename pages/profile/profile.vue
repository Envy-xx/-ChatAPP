<template>
  <view class="page">
    <block v-if="!editing">
      <view class="profile-card">
        <image class="avatar" :src="profile.avatar" mode="aspectFill"></image>
        <view class="profile-main">
          <text class="nickname">{{ profile.nickname || '未设置昵称' }}</text>
          <view class="state-row">
            <view class="green-dot" :class="{ offline: profile.onlineStatus !== 'online' }"></view>
            <text>{{ profile.onlineStatus === 'online' ? '在线' : '离线' }}</text>
          </view>
          <text class="signature">{{ profile.signature || '还没有填写个人签名' }}</text>
        </view>
      </view>

      <view class="info-list">
        <view class="info-item">
          <text class="info-title">账号</text>
          <text class="info-value">{{ profile.account || '-' }}</text>
        </view>
        <view class="info-item">
          <text class="info-title">手机号</text>
          <text class="info-value">{{ profile.phone || '未绑定' }}</text>
        </view>
        <view class="info-item">
          <text class="info-title">昵称</text>
          <text class="info-value">{{ profile.nickname || '未填写' }}</text>
        </view>
        <view class="info-item">
          <text class="info-title">性别</text>
          <text class="info-value">{{ profile.gender || '未填写' }}</text>
        </view>
        <view class="info-item">
          <text class="info-title">年龄</text>
          <text class="info-value">{{ profile.age || '未填写' }}</text>
        </view>
        <view class="info-item">
          <text class="info-title">个人签名</text>
          <text class="info-value">{{ profile.signature || '未填写' }}</text>
        </view>
        <view class="info-item">
          <text class="info-title">所在地</text>
          <text class="info-value">{{ profile.location || '未填写' }}</text>
        </view>
      </view>

      <button class="primary-btn" @tap="startEdit">编辑信息</button>
      <button class="primary-btn secondary" @tap="showBindPhonePanel">{{ profile.phone ? '更换手机号' : '绑定手机号' }}</button>
      <button class="logout-btn" @tap="showLogoutConfirm">退出登录</button>
    </block>

    <block v-else>
      <view class="edit-head">
        <text class="edit-title">编辑个人资料</text>
        <text class="edit-cancel" @tap="cancelEdit">取消</text>
      </view>
      <view class="form-card">
        <view class="avatar-box" @tap="changeAvatar">
          <image class="avatar large" :src="editForm.avatar" mode="aspectFill"></image>
          <text class="avatar-tip">{{ uploadingAvatar ? '上传中' : '换头像' }}</text>
        </view>
        <view class="form-row">
          <text class="label">昵称</text>
          <input v-model="editForm.nickname" class="input" placeholder="请输入昵称" placeholder-class="placeholder" />
        </view>
        <view class="form-row">
          <text class="label">性别</text>
          <picker :range="genderOptions" :value="genderIndex" @change="changeGender">
            <view class="picker-value">{{ editForm.gender || '请选择性别' }}</view>
          </picker>
        </view>
        <view class="form-row">
          <text class="label">年龄</text>
          <input v-model="editForm.age" class="input" type="number" placeholder="请输入年龄" placeholder-class="placeholder" />
        </view>
        <view class="form-row">
          <text class="label">个人签名</text>
          <input v-model="editForm.signature" class="input" placeholder="写一句状态签名" placeholder-class="placeholder" />
        </view>
        <view class="form-row">
          <text class="label">所在地</text>
          <input v-model="editForm.location" class="input" placeholder="例如：湖南 长沙" placeholder-class="placeholder" />
        </view>
        <button class="save-btn" :loading="saving" :disabled="saving || uploadingAvatar" @tap="saveProfile">保存</button>
      </view>
    </block>

    <view v-if="logoutVisible" class="sheet-mask" @tap="hideLogoutConfirm">
      <view class="sheet" @tap.stop>
        <text class="sheet-title">退出登录</text>
        <text class="sheet-desc">退出后需要重新登录才能接收新消息。</text>
        <view class="sheet-actions">
          <button class="sheet-btn ghost" @tap="hideLogoutConfirm">取消</button>
          <button class="sheet-btn danger" @tap="logout">确定退出</button>
        </view>
      </view>
    </view>

    <view v-if="bindPhoneVisible" class="sheet-mask" @tap="hideBindPhonePanel">
      <view class="sheet" @tap.stop>
        <text class="sheet-title">{{ profile.phone ? '更换手机号' : '绑定手机号' }}</text>
        <block v-if="!profile.phone">
          <view class="form-row">
            <text class="label">手机号</text>
            <input v-model="bindPhoneForm.phone" class="input" type="number" placeholder="请输入手机号" placeholder-class="placeholder" />
          </view>
          <view class="form-row">
            <text class="label">短信验证码</text>
            <view class="code-row">
              <input v-model="bindPhoneForm.code" class="input code-input" type="number" placeholder="验证码" placeholder-class="placeholder" />
              <button class="code-btn" :disabled="sendingBindCode || bindSeconds > 0" :loading="sendingBindCode" @tap="sendBindCode">
                {{ bindSeconds > 0 ? `${bindSeconds}s` : '获取验证码' }}
              </button>
            </view>
          </view>
        </block>
        <block v-else-if="bindPhoneStep === 'current'">
          <view class="form-row">
            <text class="label">当前手机号</text>
            <view class="readonly-input">{{ maskedPhone(profile.phone) }}</view>
          </view>
          <view class="form-row">
            <text class="label">当前手机号验证码</text>
            <view class="code-row">
              <input v-model="bindPhoneForm.currentCode" class="input code-input" type="number" placeholder="验证码" placeholder-class="placeholder" />
              <button class="code-btn" :disabled="sendingBindCode || bindSeconds > 0" :loading="sendingBindCode" @tap="sendCurrentPhoneCode">
                {{ bindSeconds > 0 ? `${bindSeconds}s` : '获取验证码' }}
              </button>
            </view>
          </view>
        </block>
        <block v-else>
          <view class="form-row">
            <text class="label">新手机号</text>
            <input v-model="bindPhoneForm.newPhone" class="input" type="number" placeholder="请输入新手机号" placeholder-class="placeholder" />
          </view>
          <view class="form-row">
            <text class="label">新手机号验证码</text>
            <view class="code-row">
              <input v-model="bindPhoneForm.newCode" class="input code-input" type="number" placeholder="验证码" placeholder-class="placeholder" />
              <button class="code-btn" :disabled="sendingBindCode || bindSeconds > 0" :loading="sendingBindCode" @tap="sendNewPhoneCode">
                {{ bindSeconds > 0 ? `${bindSeconds}s` : '获取验证码' }}
              </button>
            </view>
          </view>
        </block>
        <view class="sheet-actions">
          <button class="sheet-btn ghost" @tap="hideBindPhonePanel">取消</button>
          <button v-if="profile.phone && bindPhoneStep === 'current'" class="sheet-btn" :loading="bindingPhone" :disabled="bindingPhone" @tap="verifyCurrentPhone">下一步</button>
          <button v-else class="sheet-btn" :loading="bindingPhone" :disabled="bindingPhone" @tap="bindPhone">保存</button>
        </view>
      </view>
    </view>
  </view>
</template>

<script>
import { uploadImageApi } from '../../api/upload.js'
import { logoutApi } from '../../api/auth.js'
import { bindPhoneApi, getCurrentUserApi, sendBindPhoneCodeApi, sendNewPhoneCodeApi, updateCurrentUserApi, verifyCurrentPhoneCodeApi } from '../../api/user.js'
import { clearAuth, getUser, setUser } from '../../utils/auth-store.js'
import { closeChatSocket } from '../../utils/socket.js'

function blankProfile() {
  return {
    avatar: '',
    nickname: '',
    signature: '',
    gender: '',
    age: '',
    location: '',
    account: '',
    phone: '',
    onlineStatus: 'offline'
  }
}

export default {
  data() {
    return {
      editing: false,
      saving: false,
      uploadingAvatar: false,
      logoutVisible: false,
      bindPhoneVisible: false,
      bindingPhone: false,
      sendingBindCode: false,
      bindSeconds: 0,
      bindTimer: null,
      bindPhoneStep: 'bind',
      genderOptions: ['男', '女', '保密'],
      profile: blankProfile(),
      editForm: blankProfile(),
      bindPhoneForm: {
        phone: '',
        code: '',
        currentCode: '',
        newPhone: '',
        newCode: ''
      }
    }
  },
  computed: {
    genderIndex() {
      const index = this.genderOptions.indexOf(this.editForm.gender)
      return index === -1 ? 2 : index
    }
  },
  onShow() {
    if (!this.editing) {
      this.loadProfile()
    }
  },
  onUnload() {
    if (this.bindTimer) clearInterval(this.bindTimer)
  },
  methods: {
    async loadProfile() {
      const cachedUser = getUser()
      if (cachedUser) {
        this.profile = this.formatProfile(cachedUser)
      }
      try {
        const user = await getCurrentUserApi()
        setUser(user)
        this.profile = this.formatProfile(user)
      } catch (error) {
        if (!cachedUser) {
          uni.showToast({ title: error.message || '个人信息加载失败', icon: 'none' })
        }
      }
    },
    formatProfile(user) {
      const nickname = user.nickname || user.account || '未登录用户'
      return {
        avatar: user.avatarUrl || `https://dummyimage.com/140x140/f1f1f1/222&text=${encodeURIComponent(nickname.slice(0, 1))}`,
        nickname,
        signature: user.signature || '',
        gender: user.gender || '',
        age: user.age || '',
        location: user.location || '',
        account: user.account || '',
        phone: user.phone || '',
        onlineStatus: user.onlineStatus || 'offline'
      }
    },
    startEdit() {
      this.editForm = { ...this.profile }
      this.editing = true
    },
    cancelEdit() {
      if (this.saving || this.uploadingAvatar) return
      this.editing = false
      this.editForm = blankProfile()
    },
    changeGender({ detail }) {
      this.editForm.gender = this.genderOptions[Number(detail.value)] || '保密'
    },
    changeAvatar() {
      if (!this.editing || this.uploadingAvatar) return
      uni.chooseImage({
        count: 1,
        sizeType: ['compressed'],
        sourceType: ['album', 'camera'],
        success: async ({ tempFilePaths }) => {
          const filePath = tempFilePaths && tempFilePaths[0]
          if (!filePath) return
          this.uploadingAvatar = true
          uni.showLoading({ title: '上传中' })
          try {
            const uploaded = await uploadImageApi(filePath)
            this.editForm.avatar = uploaded.url
            uni.showToast({ title: '头像已上传', icon: 'success' })
          } catch (error) {
            uni.showToast({ title: error.message || '头像上传失败', icon: 'none' })
          } finally {
            this.uploadingAvatar = false
            uni.hideLoading()
          }
        }
      })
    },
    async saveProfile() {
      const nickname = this.editForm.nickname.trim()
      if (!nickname) {
        uni.showToast({ title: '请输入昵称', icon: 'none' })
        return
      }
      const age = this.editForm.age === '' ? null : Number(this.editForm.age)
      if (age !== null && (!Number.isInteger(age) || age < 0 || age > 150)) {
        uni.showToast({ title: '请输入正确年龄', icon: 'none' })
        return
      }
      this.saving = true
      try {
        const user = await updateCurrentUserApi({
          nickname,
          avatarUrl: this.editForm.avatar.trim(),
          signature: this.editForm.signature.trim(),
          gender: this.editForm.gender.trim(),
          age,
          location: this.editForm.location.trim()
        })
        setUser(user)
        this.profile = this.formatProfile(user)
        this.editing = false
        uni.showToast({ title: '保存成功', icon: 'success' })
      } catch (error) {
        uni.showToast({ title: error.message || '保存失败', icon: 'none' })
      } finally {
        this.saving = false
      }
    },
    showLogoutConfirm() {
      this.logoutVisible = true
    },
    hideLogoutConfirm() {
      this.logoutVisible = false
    },
    showBindPhonePanel() {
      this.bindPhoneForm = {
        phone: '',
        code: '',
        currentCode: '',
        newPhone: '',
        newCode: ''
      }
      this.bindPhoneStep = this.profile.phone ? 'current' : 'bind'
      this.resetBindCountdown()
      this.bindPhoneVisible = true
    },
    hideBindPhonePanel() {
      if (this.bindingPhone) return
      this.bindPhoneVisible = false
    },
    async sendBindCode() {
      const phone = this.bindPhoneForm.phone.trim()
      if (!/^1\d{10}$/.test(phone)) {
        uni.showToast({ title: '请输入正确手机号', icon: 'none' })
        return
      }
      this.sendingBindCode = true
      try {
        await sendBindPhoneCodeApi(phone)
        uni.showToast({ title: '验证码已发送', icon: 'success' })
        this.startBindCountdown()
      } catch (error) {
        uni.showToast({ title: error.message || '发送失败', icon: 'none' })
      } finally {
        this.sendingBindCode = false
      }
    },
    async sendCurrentPhoneCode() {
      const phone = this.profile.phone
      if (!/^1\d{10}$/.test(phone)) {
        uni.showToast({ title: '当前手机号不可用', icon: 'none' })
        return
      }
      this.sendingBindCode = true
      try {
        await sendBindPhoneCodeApi(phone)
        uni.showToast({ title: '验证码已发送', icon: 'success' })
        this.startBindCountdown()
      } catch (error) {
        uni.showToast({ title: error.message || '发送失败', icon: 'none' })
      } finally {
        this.sendingBindCode = false
      }
    },
    async verifyCurrentPhone() {
      const code = this.bindPhoneForm.currentCode.trim()
      if (!code) {
        uni.showToast({ title: '请输入当前手机号验证码', icon: 'none' })
        return
      }
      this.bindingPhone = true
      try {
        await verifyCurrentPhoneCodeApi(code)
        this.bindPhoneStep = 'new'
        this.resetBindCountdown()
        uni.showToast({ title: '验证通过', icon: 'success' })
      } catch (error) {
        uni.showToast({ title: error.message || '验证失败', icon: 'none' })
      } finally {
        this.bindingPhone = false
      }
    },
    async sendNewPhoneCode() {
      const phone = this.bindPhoneForm.newPhone.trim()
      if (!/^1\d{10}$/.test(phone)) {
        uni.showToast({ title: '请输入正确手机号', icon: 'none' })
        return
      }
      if (phone === this.profile.phone) {
        uni.showToast({ title: '新手机号不能与当前手机号相同', icon: 'none' })
        return
      }
      this.sendingBindCode = true
      try {
        await sendNewPhoneCodeApi(phone)
        uni.showToast({ title: '验证码已发送', icon: 'success' })
        this.startBindCountdown()
      } catch (error) {
        uni.showToast({ title: error.message || '发送失败', icon: 'none' })
      } finally {
        this.sendingBindCode = false
      }
    },
    startBindCountdown() {
      this.bindSeconds = 60
      if (this.bindTimer) clearInterval(this.bindTimer)
      this.bindTimer = setInterval(() => {
        this.bindSeconds -= 1
        if (this.bindSeconds <= 0) {
          clearInterval(this.bindTimer)
          this.bindTimer = null
        }
      }, 1000)
    },
    resetBindCountdown() {
      this.bindSeconds = 0
      if (this.bindTimer) {
        clearInterval(this.bindTimer)
        this.bindTimer = null
      }
    },
    async bindPhone() {
      const phone = this.profile.phone ? this.bindPhoneForm.newPhone.trim() : this.bindPhoneForm.phone.trim()
      const code = this.profile.phone ? this.bindPhoneForm.newCode.trim() : this.bindPhoneForm.code.trim()
      if (!/^1\d{10}$/.test(phone) || !code) {
        uni.showToast({ title: '请填写手机号和验证码', icon: 'none' })
        return
      }
      if (this.profile.phone && phone === this.profile.phone) {
        uni.showToast({ title: '新手机号不能与当前手机号相同', icon: 'none' })
        return
      }
      this.bindingPhone = true
      try {
        const user = await bindPhoneApi({ phone, code })
        setUser(user)
        this.profile = this.formatProfile(user)
        this.bindPhoneVisible = false
        uni.showToast({ title: '绑定成功', icon: 'success' })
      } catch (error) {
        uni.showToast({ title: error.message || '绑定失败', icon: 'none' })
      } finally {
        this.bindingPhone = false
      }
    },
    maskedPhone(phone) {
      return /^1\d{10}$/.test(phone) ? `${phone.slice(0, 3)}****${phone.slice(7)}` : phone
    },
    async logout() {
      try {
        await logoutApi()
      } catch (error) {
      } finally {
        closeChatSocket()
        clearAuth()
        uni.reLaunch({ url: '/pages/index/index' })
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

.profile-card {
  display: flex;
  align-items: center;
  padding: 34rpx;
  border-radius: 28rpx;
  background: #fff;
}

.avatar {
  width: 132rpx;
  height: 132rpx;
  border-radius: 50%;
  margin-right: 28rpx;
  background: #ddd;
}

.avatar.large {
  width: 148rpx;
  height: 148rpx;
  margin-right: 0;
}

.avatar-box {
  position: relative;
  width: 148rpx;
  height: 168rpx;
  margin: 6rpx auto 22rpx;
}

.avatar-tip {
  position: absolute;
  left: 8rpx;
  right: 8rpx;
  bottom: 4rpx;
  height: 36rpx;
  line-height: 36rpx;
  border-radius: 18rpx;
  color: #fff;
  text-align: center;
  font-size: 20rpx;
  background: rgba(0, 0, 0, .55);
}

.profile-main {
  flex: 1;
  min-width: 0;
}

.nickname {
  display: block;
  color: #111;
  font-size: 40rpx;
  font-weight: 800;
}

.state-row {
  display: flex;
  align-items: center;
  margin-top: 8rpx;
  color: #666;
  font-size: 26rpx;
}

.green-dot {
  width: 18rpx;
  height: 18rpx;
  margin-right: 10rpx;
  border-radius: 50%;
  background: #35c46f;
}

.green-dot.offline {
  background: #c8c8c8;
}

.signature {
  display: block;
  margin-top: 12rpx;
  color: #888;
  font-size: 26rpx;
  overflow: hidden;
  white-space: nowrap;
  text-overflow: ellipsis;
}

.info-list,
.form-card {
  margin-top: 26rpx;
  border-radius: 24rpx;
  background: #fff;
}

.info-list {
  padding: 0 26rpx;
}

.info-item {
  display: flex;
  justify-content: space-between;
  align-items: center;
  min-height: 92rpx;
  border-bottom: 1rpx solid #f0f0f0;
}

.info-title {
  color: #111;
  font-size: 30rpx;
}

.info-value {
  max-width: 430rpx;
  color: #888;
  text-align: right;
  font-size: 28rpx;
  overflow: hidden;
  white-space: nowrap;
  text-overflow: ellipsis;
}

.primary-btn,
.logout-btn,
.save-btn {
  height: 82rpx;
  line-height: 82rpx;
  margin-top: 30rpx;
  border-radius: 22rpx;
  font-size: 30rpx;
}

.primary-btn,
.save-btn {
  color: #fff;
  background: #12a8f4;
}

.primary-btn.secondary {
  color: #12a8f4;
  background: #eaf7ff;
}

.logout-btn {
  color: #ff4d4f;
  background: #fff;
}

.edit-head {
  display: flex;
  align-items: center;
  justify-content: space-between;
  padding: 8rpx 4rpx 22rpx;
}

.edit-title {
  color: #111;
  font-size: 40rpx;
  font-weight: 800;
}

.edit-cancel {
  color: #12a8f4;
  font-size: 28rpx;
}

.form-card {
  padding: 24rpx 26rpx 30rpx;
}

.form-row {
  padding-top: 22rpx;
}

.label {
  display: block;
  margin-bottom: 12rpx;
  color: #333;
  font-size: 26rpx;
  font-weight: 700;
}

.input,
.picker-value,
.readonly-input {
  height: 78rpx;
  padding: 0 22rpx;
  border-radius: 18rpx;
  color: #111;
  font-size: 28rpx;
  background: #f6f6f6;
}

.readonly-input {
  line-height: 78rpx;
  color: #666;
}

.code-row {
  display: flex;
  align-items: center;
}

.code-input {
  flex: 1;
  min-width: 0;
}

.code-btn {
  width: 190rpx;
  height: 78rpx;
  line-height: 78rpx;
  margin-left: 16rpx;
  border-radius: 18rpx;
  color: #fff;
  font-size: 25rpx;
  background: #12a8f4;
}

.picker-value {
  line-height: 78rpx;
}

.placeholder {
  color: #aaa;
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
  padding: 34rpx 30rpx calc(34rpx + env(safe-area-inset-bottom));
  border-radius: 28rpx 28rpx 0 0;
  background: #fff;
}

.sheet-title,
.sheet-desc {
  display: block;
}

.sheet-title {
  color: #111;
  font-size: 34rpx;
  font-weight: 800;
}

.sheet-desc {
  margin-top: 14rpx;
  color: #888;
  font-size: 26rpx;
  line-height: 38rpx;
}

.sheet-actions {
  display: flex;
  align-items: center;
  margin-top: 28rpx;
}

.sheet-btn {
  flex: 1;
  height: 76rpx;
  line-height: 76rpx;
  margin: 0;
  border-radius: 22rpx;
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

.sheet-btn.danger {
  background: #ff4d4f;
}
</style>
