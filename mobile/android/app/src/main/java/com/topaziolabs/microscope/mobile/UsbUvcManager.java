package com.topaziolabs.microscope.mobile;

import android.app.PendingIntent;
import android.content.BroadcastReceiver;
import android.content.Context;
import android.content.Intent;
import android.content.IntentFilter;
import android.hardware.usb.UsbConstants;
import android.hardware.usb.UsbDevice;
import android.hardware.usb.UsbManager;
import android.os.Build;

import java.util.ArrayList;
import java.util.Collections;
import java.util.List;

/**
 * Public-API USB discovery only. It deliberately does not claim an interface
 * or decode a UVC stream. A device must be selected before permission is asked.
 */
final class UsbUvcManager {
    static final String ACTION_PERMISSION = "com.topaziolabs.microscope.USB_PERMISSION";

    interface Listener {
        void onDevicesChanged(List<UsbDevice> devices);
        void onPermissionResult(UsbDevice device, boolean granted);
    }

    private final Context context;
    private final UsbManager usbManager;
    private final Listener listener;
    private final BroadcastReceiver receiver = new BroadcastReceiver() {
        @Override public void onReceive(Context receiverContext, Intent intent) {
            String action = intent.getAction();
            if (ACTION_PERMISSION.equals(action)) {
                UsbDevice device = intent.getParcelableExtra(UsbManager.EXTRA_DEVICE);
                boolean granted = intent.getBooleanExtra(UsbManager.EXTRA_PERMISSION_GRANTED, false);
                if (device != null) listener.onPermissionResult(device, granted);
            }
            if (UsbManager.ACTION_USB_DEVICE_ATTACHED.equals(action)
                    || UsbManager.ACTION_USB_DEVICE_DETACHED.equals(action)
                    || ACTION_PERMISSION.equals(action)) {
                notifyDevices();
            }
        }
    };

    UsbUvcManager(Context context, Listener listener) {
        this.context = context.getApplicationContext();
        this.usbManager = (UsbManager) this.context.getSystemService(Context.USB_SERVICE);
        this.listener = listener;
    }

    void start() {
        IntentFilter filter = new IntentFilter();
        filter.addAction(ACTION_PERMISSION);
        filter.addAction(UsbManager.ACTION_USB_DEVICE_ATTACHED);
        filter.addAction(UsbManager.ACTION_USB_DEVICE_DETACHED);
        if (Build.VERSION.SDK_INT >= 33) {
            context.registerReceiver(receiver, filter, Context.RECEIVER_NOT_EXPORTED);
        } else {
            context.registerReceiver(receiver, filter);
        }
        notifyDevices();
    }

    void stop() {
        try { context.unregisterReceiver(receiver); } catch (IllegalArgumentException ignored) { }
    }

    List<UsbDevice> listVideoDevices() {
        if (usbManager == null) return Collections.emptyList();
        List<UsbDevice> result = new ArrayList<>();
        for (UsbDevice device : usbManager.getDeviceList().values()) {
            if (hasVideoInterface(device)) result.add(device);
        }
        return result;
    }

    void requestPermission(UsbDevice device) {
        if (usbManager == null || device == null) return;
        PendingIntent permissionIntent = PendingIntent.getBroadcast(
                context, 0, new Intent(ACTION_PERMISSION),
                PendingIntent.FLAG_UPDATE_CURRENT | PendingIntent.FLAG_MUTABLE);
        usbManager.requestPermission(device, permissionIntent);
    }

    boolean hasPermission(UsbDevice device) {
        return usbManager != null && device != null && usbManager.hasPermission(device);
    }

    private void notifyDevices() { listener.onDevicesChanged(listVideoDevices()); }

    private static boolean hasVideoInterface(UsbDevice device) {
        for (int i = 0; i < device.getInterfaceCount(); i++) {
            if (device.getInterface(i).getInterfaceClass() == UsbConstants.USB_CLASS_VIDEO) return true;
        }
        return false;
    }
}
