// emin_aqid: feeds a simulated cabin air-quality index into VHAL.
#include <android-base/logging.h>

#include <IVhalClient.h>

#include <chrono>
#include <cmath>
#include <memory>
#include <thread>

namespace {

using ::android::frameworks::automotive::vhal::IVhalClient;

constexpr int32_t kCabinAqiProp = 0x21600A01;  // VENDOR | GLOBAL | FLOAT
constexpr int32_t kGlobalArea = 0;
constexpr auto kUpdatePeriod = std::chrono::seconds(5);

std::shared_ptr<IVhalClient> connectToVhal() {
    while (true) {
        std::shared_ptr<IVhalClient> client = IVhalClient::tryCreate();
        if (client != nullptr) {
            return client;
        }
        LOG(WARNING) << "VHAL not ready, retrying in 1s";
        std::this_thread::sleep_for(std::chrono::seconds(1));
    }
}

}  // namespace

int main() {
    LOG(INFO) << "emin_aqid starting";
    std::shared_ptr<IVhalClient> vhal = connectToVhal();
    LOG(INFO) << "connected to VHAL";

    int step = 0;
    while (true) {
        float aqi = 60.0f + 50.0f * std::sin(step * 0.3f);
        auto value = vhal->createHalPropValue(kCabinAqiProp, kGlobalArea);
        value->setFloatValues({aqi});
        auto result = vhal->setValueSync(*value);
        if (!result.ok()) {
            LOG(ERROR) << "setValueSync failed: " << result.error();
        } else {
            LOG(INFO) << "CABIN_AQI=" << aqi;
        }
        step++;
        std::this_thread::sleep_for(kUpdatePeriod);
    }
    return 0;
}
