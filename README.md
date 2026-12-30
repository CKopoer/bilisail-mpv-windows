# BiliSail Windows libmpv

本仓库构建带 DirectComposition 视频处理器回调的 Windows x64 和 ARM64 libmpv SDK。BiliSail 在客户端仓库中固定版本和归档 SHA-256。普通客户端 CI 只下载对应架构的 SDK。

## 发布

更新补丁时同步客户端 `windows/native/layered/processor.h` 和 `processor.patch`。在 main 上手动运行 [Build Windows SDKs](.github/workflows/build.yml)，输入未使用的版本号，例如 `v1.0.0`。两种架构验证通过后发布 ZIP、SHA256SUMS、源码和许可说明。客户端更新固定版本、两份摘要和适用的 CMake 来源校验后再构建。

## 本地重建

使用 Linux x86-64 和 Docker。在仓库根目录执行以下命令，按需把 x64 改为 arm64。构建容器会在 recipe 目录写入文件，每次构建使用新的空目录。

```sh
arch=x64
image=$(awk -v arch="$arch" '$2=="arch:" && $3==arch {getline; print $2}' .github/workflows/build.yml)
git clone https://github.com/CKopoer/libmpv-win32-video-cmake.git recipe
git -C recipe checkout --detach ff27455342b1908224fe10119dd880fa806bceb8
docker run --rm -v "$PWD:/src" -w /src/recipe -e SDK_ARCH="$arch" -e BUILD_IMAGE="$image" \
  "$image" bash -c 'git config --global --add safe.directory "$PWD" && bash ../build.sh'
```

产物为 `recipe/mpv-dev-windows-<arch>.zip`。将本地归档的绝对路径和 SHA-256 通过 `BILISAIL_WINDOWS_LAYERED_SDK` 和 `BILISAIL_WINDOWS_LAYERED_SHA256` 传给匹配的 BiliSail Windows 构建。来源和许可见 [THIRD_PARTY_NOTICES.md](THIRD_PARTY_NOTICES.md)。
