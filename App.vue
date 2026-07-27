<script>
export default {
  onLaunch() {
    console.log('App Launch')
  },
  onShow() {
    console.log('App Show')
  },
  onHide() {
    console.log('App Hide')
  }
}
</script>

<style>
page {
  min-height: 100%;
  background: #f7f7f7;
  color: #111;
  font-family: "PingFang SC", "Microsoft YaHei", sans-serif;
}

view,
text,
input,
button,
textarea {
  box-sizing: border-box;
}

button {
  margin: 0;
  border: 0;
}

button::after {
  border: 0;
}

.safe-page {
  min-height: 100vh;
  padding: 32rpx;
  background: #f7f7f7;
}

.card {
  border-radius: 32rpx;
  background: #fff;
  box-shadow: 0 12rpx 36rpx rgba(0, 0, 0, .04);
}

.primary-btn {
  height: 92rpx;
  line-height: 92rpx;
  border-radius: 26rpx;
  color: #fff;
  font-size: 31rpx;
  font-weight: 700;
  background: #12a8f4;
}

.ghost-btn {
  height: 84rpx;
  line-height: 84rpx;
  border-radius: 24rpx;
  color: #12a8f4;
  font-size: 28rpx;
  background: #eef8ff;
}
</style>
