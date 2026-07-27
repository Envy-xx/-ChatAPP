<template>
  <view class="safe-page register-page">
    <view class="top-copy">
      <text class="eyebrow">Create Account</text>
      <text class="page-title">注册闪聊账号</text>
      <text class="page-desc">注册后即可使用账号或手机号登录。</text>
    </view>

    <view class="card register-card">
      <view class="form-item">
        <text class="label">昵称</text>
        <input v-model="form.nickname" class="input" placeholder="例如：小林" placeholder-class="placeholder" />
      </view>
      <view class="form-item">
        <text class="label">账号</text>
        <input v-model="form.account" class="input" placeholder="例如：linxia" placeholder-class="placeholder" />
      </view>
      <view class="form-item">
        <text class="label">手机号</text>
        <input v-model="form.phone" class="input" type="number" placeholder="请输入手机号" placeholder-class="placeholder" />
      </view>
      <view class="form-item">
        <text class="label">短信验证码</text>
        <view class="code-row">
          <input v-model="form.smsCode" class="input code-input" type="number" placeholder="请输入验证码" placeholder-class="placeholder" />
          <button class="code-btn" :disabled="sendingCode || codeSeconds > 0" :loading="sendingCode" @tap="sendCode">
            {{ codeSeconds > 0 ? `${codeSeconds}s` : '获取验证码' }}
          </button>
        </view>
      </view>
      <view class="form-item">
        <text class="label">密码</text>
        <input v-model="form.password" class="input" password placeholder="设置登录密码" placeholder-class="placeholder" />
      </view>
      <view class="form-item">
        <text class="label">确认密码</text>
        <input v-model="form.confirm" class="input" password placeholder="再次输入密码" placeholder-class="placeholder" />
      </view>

      <button class="primary-btn" :loading="loading" :disabled="loading" @tap="register">完成注册</button>
      <button class="ghost-btn back-btn" @tap="goLogin">已有账号，去登录</button>
    </view>
  </view>
</template>

<script>
import { registerApi, sendAuthSmsCodeApi } from '../../api/auth.js'

export default {
  data() {
    return {
      loading: false,
      sendingCode: false,
      codeSeconds: 0,
      codeTimer: null,
      form: {
        account: '',
        nickname: '',
        phone: '',
        smsCode: '',
        password: '',
        confirm: ''
      }
    }
  },
  onUnload() {
    if (this.codeTimer) clearInterval(this.codeTimer)
  },
  methods: {
    async sendCode() {
      const phone = this.form.phone.trim()
      if (!/^1\d{10}$/.test(phone)) {
        uni.showToast({ title: '请输入正确手机号', icon: 'none' })
        return
      }
      this.sendingCode = true
      try {
        await sendAuthSmsCodeApi({ phone, scene: 'register' })
        uni.showToast({ title: '验证码已发送', icon: 'success' })
        this.startCodeCountdown()
      } catch (error) {
        uni.showToast({ title: error.message || '发送失败', icon: 'none' })
      } finally {
        this.sendingCode = false
      }
    },
    startCodeCountdown() {
      this.codeSeconds = 60
      if (this.codeTimer) clearInterval(this.codeTimer)
      this.codeTimer = setInterval(() => {
        this.codeSeconds -= 1
        if (this.codeSeconds <= 0) {
          clearInterval(this.codeTimer)
          this.codeTimer = null
        }
      }, 1000)
    },
    async register() {
      const account = this.form.account.trim()
      const nickname = this.form.nickname.trim()
      const phone = this.form.phone.trim()
      const smsCode = this.form.smsCode.trim()
      const password = this.form.password
      const confirm = this.form.confirm

      if (!nickname) {
        uni.showToast({ title: '请输入昵称', icon: 'none' })
        return
      }
      if (!account) {
        uni.showToast({ title: '请输入账号', icon: 'none' })
        return
      }
      if (!phone) {
        uni.showToast({ title: '请输入手机号', icon: 'none' })
        return
      }
      if (!smsCode) {
        uni.showToast({ title: '请输入短信验证码', icon: 'none' })
        return
      }
      if (password.length < 6) {
        uni.showToast({ title: '密码至少6位', icon: 'none' })
        return
      }
      if (password !== confirm) {
        uni.showToast({ title: '两次密码不一致', icon: 'none' })
        return
      }

      this.loading = true
      try {
        await registerApi({
          account,
          phone,
          smsCode,
          password,
          nickname
        })
        uni.showToast({ title: '注册成功', icon: 'success' })
        setTimeout(() => {
          uni.navigateBack()
        }, 700)
      } catch (error) {
        uni.showToast({ title: error.message || '注册失败', icon: 'none' })
      } finally {
        this.loading = false
      }
    },
    goLogin() {
      uni.navigateBack()
    }
  }
}
</script>

<style scoped>
.register-page {
  padding-top: 72rpx;
}

.top-copy {
  margin-bottom: 32rpx;
}

.eyebrow {
  color: #f0a34a;
  font-size: 24rpx;
  font-weight: 900;
  letter-spacing: 4rpx;
  text-transform: uppercase;
}

.page-title,
.page-desc {
  display: block;
}

.page-title {
  margin-top: 16rpx;
  color: #1f2b24;
  font-size: 52rpx;
  font-weight: 900;
}

.page-desc {
  width: 560rpx;
  margin-top: 12rpx;
  color: #7b8379;
  font-size: 27rpx;
  line-height: 42rpx;
}

.register-card {
  padding: 36rpx 32rpx 34rpx;
}

.form-item {
  margin-bottom: 24rpx;
}

.label {
  display: block;
  margin-bottom: 12rpx;
  color: #334139;
  font-size: 26rpx;
  font-weight: 800;
}

.input {
  height: 94rpx;
  padding: 0 28rpx;
  border-radius: 28rpx;
  border: 2rpx solid rgba(27, 107, 84, .12);
  color: #1f2b24;
  font-size: 30rpx;
  background: rgba(255, 255, 255, .84);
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
  height: 94rpx;
  line-height: 94rpx;
  margin-left: 16rpx;
  border-radius: 28rpx;
  color: #fff;
  font-size: 25rpx;
  background: #1b6b54;
}

.placeholder {
  color: #a8afa8;
}

.back-btn {
  margin-top: 20rpx;
}
</style>
