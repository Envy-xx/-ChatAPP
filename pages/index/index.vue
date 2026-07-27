<template>
  <view class="login-page">
    <view class="orb orb-left"></view>
    <view class="orb orb-right"></view>

    <view class="brand-block">
      <view class="logo-mark">聊</view>
      <text class="app-name">闪聊 Chat</text>
      <text class="app-slogan">实时消息、好友状态、离线提醒</text>
    </view>

    <view class="login-card card">
      <view class="card-head">
        <text class="title">欢迎回来</text>
        <text class="subtitle">登录后进入消息列表</text>
      </view>

      <view class="login-tabs">
        <text class="login-tab" :class="{ active: loginMode === 'password' }" @tap="loginMode = 'password'">密码登录</text>
        <text class="login-tab" :class="{ active: loginMode === 'sms' }" @tap="loginMode = 'sms'">验证码登录</text>
      </view>

      <block v-if="loginMode === 'password'">
      <view class="form-item">
        <text class="label">账号</text>
        <input v-model="form.account" class="input" placeholder="请输入手机号或用户名" placeholder-class="placeholder" />
      </view>
      <view class="form-item">
        <text class="label">密码</text>
        <input v-model="form.password" class="input" password placeholder="请输入密码" placeholder-class="placeholder" />
      </view>

      <view class="form-row">
        <text class="muted">演示账号：chat_demo</text>
        <text class="link" @tap="fillDemo">一键填充</text>
      </view>
      </block>

      <block v-else>
      <view class="form-item">
        <text class="label">手机号</text>
        <input v-model="smsForm.phone" class="input" type="number" placeholder="请输入手机号" placeholder-class="placeholder" />
      </view>
      <view class="form-item">
        <text class="label">短信验证码</text>
        <view class="code-row">
          <input v-model="smsForm.code" class="input code-input" type="number" placeholder="请输入验证码" placeholder-class="placeholder" />
          <button class="code-btn" :disabled="sendingCode || smsSeconds > 0" :loading="sendingCode" @tap="sendLoginCode">
            {{ smsSeconds > 0 ? `${smsSeconds}s` : '获取验证码' }}
          </button>
        </view>
      </view>
      <view class="form-row">
        <text class="muted">免密码登录</text>
        <text class="link" @tap="showResetPanel">忘记密码</text>
      </view>
      </block>

      <button class="primary-btn" :loading="loading" :disabled="loading" @tap="login">登录</button>
      <button class="ghost-btn register-btn" @tap="goRegister">创建新账号</button>
      <text v-if="loginMode === 'password'" class="forgot-link" @tap="showResetPanel">忘记密码？</text>
    </view>

    <view class="feature-grid">
      <view class="feature-card" v-for="item in features" :key="item.title">
        <text class="feature-icon">{{ item.icon }}</text>
        <text class="feature-title">{{ item.title }}</text>
        <text class="feature-desc">{{ item.desc }}</text>
      </view>
    </view>

    <view v-if="resetVisible" class="sheet-mask" @tap="hideResetPanel">
      <view class="sheet" @tap.stop>
        <text class="sheet-title">重置密码</text>
        <view class="form-item">
          <text class="label">手机号</text>
          <input v-model="resetForm.phone" class="input" type="number" placeholder="请输入已绑定手机号" placeholder-class="placeholder" />
        </view>
        <view class="form-item">
          <text class="label">短信验证码</text>
          <view class="code-row">
            <input v-model="resetForm.code" class="input code-input" type="number" placeholder="验证码" placeholder-class="placeholder" />
            <button class="code-btn" :disabled="sendingResetCode || resetSeconds > 0" :loading="sendingResetCode" @tap="sendResetCode">
              {{ resetSeconds > 0 ? `${resetSeconds}s` : '获取验证码' }}
            </button>
          </view>
        </view>
        <view class="form-item">
          <text class="label">新密码</text>
          <input v-model="resetForm.newPassword" class="input" password placeholder="至少6位" placeholder-class="placeholder" />
        </view>
        <view class="sheet-actions">
          <button class="sheet-btn ghost" @tap="hideResetPanel">取消</button>
          <button class="sheet-btn" :loading="resetting" :disabled="resetting" @tap="resetPassword">保存</button>
        </view>
      </view>
    </view>
  </view>
</template>

<script>
import { loginApi, logoutApi, phoneLoginApi, resetPasswordApi, sendAuthSmsCodeApi } from '../../api/auth.js'
import { clearAuth, getToken, setToken, setUser } from '../../utils/auth-store.js'
import { closeChatSocket, connectChatSocket } from '../../utils/socket.js'

export default {
  data() {
    return {
      loading: false,
      loginMode: 'password',
      sendingCode: false,
      sendingResetCode: false,
      resetting: false,
      resetVisible: false,
      smsSeconds: 0,
      resetSeconds: 0,
      smsTimer: null,
      resetTimer: null,
      form: {
        account: '',
        password: ''
      },
      smsForm: {
        phone: '',
        code: ''
      },
      resetForm: {
        phone: '',
        code: '',
        newPassword: ''
      },
      features: [
        { icon: '●', title: '实时聊天', desc: '文本与图片消息界面' },
        { icon: '◆', title: '好友管理', desc: '在线状态与好友列表' },
        { icon: '▲', title: '离线消息', desc: '待收消息提醒展示' }
      ]
    }
  },
  onUnload() {
    if (this.smsTimer) clearInterval(this.smsTimer)
    if (this.resetTimer) clearInterval(this.resetTimer)
  },
  methods: {
    fillDemo() {
      this.form.account = 'chat_demo'
      this.form.password = '123456'
    },
    async login() {
      if (this.loginMode === 'sms') {
        await this.smsLogin()
        return
      }
      const account = this.form.account.trim()
      const password = this.form.password
      if (!account) {
        uni.showToast({ title: '请输入账号', icon: 'none' })
        return
      }
      if (!password) {
        uni.showToast({ title: '请输入密码', icon: 'none' })
        return
      }

      this.loading = true
      try {
        if (getToken()) {
          try {
            await logoutApi()
          } catch (error) {
          }
          closeChatSocket()
          clearAuth()
        }
        const data = await loginApi({ account, password })
        this.afterLogin(data)
      } catch (error) {
        uni.showToast({ title: error.message || '登录失败', icon: 'none' })
      } finally {
        this.loading = false
      }
    },
    async smsLogin() {
      const phone = this.smsForm.phone.trim()
      const code = this.smsForm.code.trim()
      if (!/^1\d{10}$/.test(phone)) {
        uni.showToast({ title: '请输入正确手机号', icon: 'none' })
        return
      }
      if (!code) {
        uni.showToast({ title: '请输入验证码', icon: 'none' })
        return
      }
      this.loading = true
      try {
        const data = await phoneLoginApi({ phone, code })
        this.afterLogin(data)
      } catch (error) {
        uni.showToast({ title: error.message || '登录失败', icon: 'none' })
      } finally {
        this.loading = false
      }
    },
    async sendLoginCode() {
      await this.sendCode(this.smsForm.phone, 'login', 'sms')
    },
    async sendResetCode() {
      await this.sendCode(this.resetForm.phone, 'reset', 'reset')
    },
    async sendCode(phoneValue, scene, target) {
      const phone = phoneValue.trim()
      if (!/^1\d{10}$/.test(phone)) {
        uni.showToast({ title: '请输入正确手机号', icon: 'none' })
        return
      }
      if (target === 'reset') this.sendingResetCode = true
      else this.sendingCode = true
      try {
        await sendAuthSmsCodeApi({ phone, scene })
        uni.showToast({ title: '验证码已发送', icon: 'success' })
        this.startCountdown(target)
      } catch (error) {
        uni.showToast({ title: error.message || '发送失败', icon: 'none' })
      } finally {
        if (target === 'reset') this.sendingResetCode = false
        else this.sendingCode = false
      }
    },
    startCountdown(target) {
      const timerName = target === 'reset' ? 'resetTimer' : 'smsTimer'
      const secondsName = target === 'reset' ? 'resetSeconds' : 'smsSeconds'
      this[secondsName] = 60
      if (this[timerName]) clearInterval(this[timerName])
      this[timerName] = setInterval(() => {
        this[secondsName] -= 1
        if (this[secondsName] <= 0) {
          clearInterval(this[timerName])
          this[timerName] = null
        }
      }, 1000)
    },
    async resetPassword() {
      const phone = this.resetForm.phone.trim()
      const code = this.resetForm.code.trim()
      const newPassword = this.resetForm.newPassword
      if (!/^1\d{10}$/.test(phone) || !code || newPassword.length < 6) {
        uni.showToast({ title: '请填写正确手机号、验证码和新密码', icon: 'none' })
        return
      }
      this.resetting = true
      try {
        await resetPasswordApi({ phone, code, newPassword })
        uni.showToast({ title: '密码已重置', icon: 'success' })
        this.hideResetPanel()
      } catch (error) {
        uni.showToast({ title: error.message || '重置失败', icon: 'none' })
      } finally {
        this.resetting = false
      }
    },
    afterLogin(data) {
      const oldToken = getToken()
      if (oldToken && oldToken !== data.token) {
        closeChatSocket()
      }
      setToken(data.token)
      setUser(data.user)
      connectChatSocket().catch(() => {})
      uni.showToast({ title: '登录成功', icon: 'success' })
      setTimeout(() => {
        uni.switchTab({ url: '/pages/chats/chats' })
      }, 300)
    },
    showResetPanel() {
      this.resetVisible = true
    },
    hideResetPanel() {
      if (this.resetting) return
      this.resetVisible = false
    },
    goRegister() {
      uni.navigateTo({ url: '/pages/register/register' })
    }
  }
}
</script>

<style scoped>
.login-page {
  position: relative;
  min-height: 100vh;
  overflow: hidden;
  padding: 64rpx 32rpx 36rpx;
  background:
    linear-gradient(135deg, rgba(27, 107, 84, .10) 25%, transparent 25%) 0 0 / 44rpx 44rpx,
    radial-gradient(circle at 18% 10%, rgba(240, 163, 74, .32), transparent 34%),
    linear-gradient(180deg, #eef7f2 0%, #fffaf0 100%);
}

.orb {
  position: absolute;
  border-radius: 999rpx;
  filter: blur(2rpx);
  opacity: .75;
}

.orb-left {
  left: -130rpx;
  top: 80rpx;
  width: 260rpx;
  height: 260rpx;
  background: #f0a34a;
}

.orb-right {
  right: -90rpx;
  top: 260rpx;
  width: 200rpx;
  height: 200rpx;
  background: #1b6b54;
}

.brand-block {
  position: relative;
  z-index: 1;
  display: flex;
  flex-direction: column;
  align-items: center;
  margin-bottom: 46rpx;
}

.logo-mark {
  width: 128rpx;
  height: 128rpx;
  line-height: 128rpx;
  border-radius: 40rpx;
  color: #fff;
  text-align: center;
  font-size: 54rpx;
  font-weight: 900;
  background: linear-gradient(145deg, #1b6b54 0%, #2f9d7c 52%, #f0a34a 100%);
  box-shadow: 0 24rpx 46rpx rgba(27, 107, 84, .28);
  transform: rotate(-6deg);
}

.app-name {
  margin-top: 30rpx;
  color: #16251d;
  font-size: 54rpx;
  font-weight: 900;
  letter-spacing: 1rpx;
}

.app-slogan {
  width: 520rpx;
  margin-top: 14rpx;
  color: #68756c;
  text-align: center;
  font-size: 26rpx;
  line-height: 40rpx;
}

.login-card {
  position: relative;
  z-index: 1;
  padding: 40rpx 34rpx 34rpx;
}

.card-head {
  margin-bottom: 28rpx;
}

.title {
  display: block;
  color: #1f2b24;
  font-size: 42rpx;
  font-weight: 900;
}

.subtitle {
  display: block;
  margin-top: 8rpx;
  color: #7b8379;
  font-size: 26rpx;
}

.form-item {
  margin-top: 24rpx;
}

.login-tabs {
  display: flex;
  padding: 6rpx;
  border-radius: 24rpx;
  background: rgba(27, 107, 84, .08);
}

.login-tab {
  flex: 1;
  height: 66rpx;
  line-height: 66rpx;
  border-radius: 20rpx;
  color: #66736b;
  text-align: center;
  font-size: 26rpx;
  font-weight: 800;
}

.login-tab.active {
  color: #fff;
  background: #1b6b54;
}

.label {
  display: block;
  margin-bottom: 12rpx;
  color: #334139;
  font-size: 26rpx;
  font-weight: 700;
}

.input {
  height: 96rpx;
  padding: 0 28rpx;
  border: 2rpx solid rgba(27, 107, 84, .12);
  border-radius: 28rpx;
  color: #1f2b24;
  font-size: 30rpx;
  background: rgba(255, 255, 255, .82);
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
  height: 96rpx;
  line-height: 96rpx;
  margin-left: 16rpx;
  border-radius: 28rpx;
  color: #fff;
  font-size: 25rpx;
  background: #1b6b54;
}

.placeholder {
  color: #a8afa8;
}

.form-row {
  display: flex;
  justify-content: space-between;
  align-items: center;
  margin: 26rpx 4rpx 34rpx;
}

.muted {
  color: #8a8d84;
  font-size: 24rpx;
}

.link {
  color: #1b6b54;
  font-size: 26rpx;
  font-weight: 800;
}

.register-btn {
  margin-top: 22rpx;
}

.forgot-link {
  display: block;
  margin-top: 20rpx;
  color: #1b6b54;
  text-align: center;
  font-size: 26rpx;
  font-weight: 800;
}

.feature-grid {
  position: relative;
  z-index: 1;
  display: flex;
  gap: 18rpx;
  margin-top: 28rpx;
}

.feature-card {
  flex: 1;
  min-height: 156rpx;
  padding: 22rpx 16rpx;
  border-radius: 28rpx;
  background: rgba(255, 252, 244, .70);
  border: 2rpx solid rgba(31, 43, 36, .06);
}

.feature-icon,
.feature-title,
.feature-desc {
  display: block;
}

.feature-icon {
  color: #f0a34a;
  font-size: 26rpx;
}

.feature-title {
  margin-top: 8rpx;
  color: #1f2b24;
  font-size: 25rpx;
  font-weight: 800;
}

.feature-desc {
  margin-top: 6rpx;
  color: #7b8379;
  font-size: 21rpx;
  line-height: 30rpx;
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
  padding: 34rpx 30rpx calc(34rpx + env(safe-area-inset-bottom));
  border-radius: 28rpx 28rpx 0 0;
  background: #fff;
}

.sheet-title {
  display: block;
  color: #1f2b24;
  font-size: 36rpx;
  font-weight: 900;
}

.sheet-actions {
  display: flex;
  align-items: center;
  margin-top: 28rpx;
}

.sheet-btn {
  flex: 1;
  height: 78rpx;
  line-height: 78rpx;
  margin: 0;
  border-radius: 22rpx;
  color: #fff;
  font-size: 28rpx;
  background: #1b6b54;
}

.sheet-btn + .sheet-btn {
  margin-left: 18rpx;
}

.sheet-btn.ghost {
  color: #555;
  background: #f0f0f0;
}
</style>
