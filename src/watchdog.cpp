#include "watchdog.h"

#include <QProcess>
#include <chrono>
#include <poll.h>
#include <sys/syscall.h>
#include <systemd/sd-daemon.h>
#include <unistd.h>

namespace {
qint64 monotonicMilliseconds() {
    using namespace std::chrono;
    return duration_cast<milliseconds>(steady_clock::now().time_since_epoch()).count();
}

class WatchdogPulse : public QTimer {
public:
    ~WatchdogPulse() override { trackMirror(0); }

    void trackMirror(qint64 pid) {
        if (m_mirrorFd >= 0)
            close(m_mirrorFd);
        m_mirrorFd = pid > 0 ? static_cast<int>(syscall(SYS_pidfd_open, pid, 0)) : -1;
    }

    bool mirrorRunning() const {
        if (m_mirrorFd < 0)
            return false;
        pollfd mirror{m_mirrorFd, POLLIN, 0};
        return poll(&mirror, 1, 0) == 0;
    }

private:
    int m_mirrorFd = -1;
};
}

Watchdog::Watchdog(const QProcess &mirror) {
    uint64_t timeoutUsec = 0;
    if (sd_watchdog_enabled(0, &timeoutUsec) <= 0)
        return;

    const int interval = static_cast<int>(qBound<uint64_t>(1, timeoutUsec / 4000, 5000));
    m_lastPulse.store(monotonicMilliseconds());
    connect(&m_mainPulse, &QTimer::timeout, this, [this] {
        m_lastPulse.store(monotonicMilliseconds());
    });
    m_mainPulse.start(qMax(1, interval / 2));

    auto *pulse = new WatchdogPulse;
    pulse->setInterval(interval);
    pulse->moveToThread(&m_worker);
    connect(&m_worker, &QThread::finished, pulse, &QObject::deleteLater);
    connect(&mirror, &QProcess::stateChanged, this, [pulse, &mirror](QProcess::ProcessState state) {
        const auto pid = state == QProcess::Running ? mirror.processId() : 0;
        QMetaObject::invokeMethod(pulse, [pulse, pid] { pulse->trackMirror(pid); }, Qt::QueuedConnection);
    });
    connect(&m_worker, &QThread::started, pulse, [pulse] {
        sd_notify(0, "WATCHDOG=1");
        pulse->start();
    });
    connect(pulse, &QTimer::timeout, pulse, [this, pulse, interval] {
        // Defer recovery until the scrcpy child exits if the GUI is stalled.
        if (monotonicMilliseconds() - m_lastPulse.load() < 2 * interval || pulse->mirrorRunning())
            sd_notify(0, "WATCHDOG=1");
    });
    m_worker.start();
}

Watchdog::~Watchdog() {
    m_worker.quit();
    m_worker.wait();
}
