#pragma once

#include <QObject>
#include <QThread>
#include <QTimer>
#include <atomic>

class QProcess;

class Watchdog final : public QObject {
public:
    explicit Watchdog(const QProcess &mirror);
    ~Watchdog() override;

private:
    QThread m_worker;
    QTimer m_mainPulse;
    std::atomic<qint64> m_lastPulse{0};
};
