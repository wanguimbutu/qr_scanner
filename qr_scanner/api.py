import frappe

@frappe.whitelist()
def get_scanner_library():
    """
    Ultimate QR Scanner - Maximum camera quality like Samsung camera
    """
    scanner_lib_code = """
/**
 * Ultimate QR Scanner - Maximum Camera Quality
 * Mimics native camera app behavior
 */

(function() {
    'use strict';

    window.QRScannerLib = window.QRScannerLib || {};

    QRScannerLib.openScanner = function(frm, options) {
        options = options || {};

        const config = {
            item_field: options.item_field || 'item_code',
            items_table: options.items_table || 'items',
            serial_field: options.serial_field || 'serial_no',
            qty_field: options.qty_field || 'qty',
            onComplete: options.onComplete || null,
            preselectedItem: options.preselectedItem || null
        };

        if (config.preselectedItem) {
            _launchScanner(frm, config.preselectedItem, config);
        } else {
            _showItemSelectionDialog(frm, config);
        }
    };

    function _showItemSelectionDialog(frm, config) {
        const item_dialog = new frappe.ui.Dialog({
            title: __('Select Item to Scan'),
            fields: [
                {
                    fieldname: 'item_code',
                    label: __('Item'),
                    fieldtype: 'Link',
                    options: 'Item',
                    reqd: 1,
                    get_query() {
                        return { filters: { 'has_serial_no': 1 } };
                    }
                },
                {
                    fieldname: 'info',
                    fieldtype: 'HTML',
                    options: '<div style="padding:10px;background:#e3f2fd;border-radius:4px;margin-top:10px;"><strong>📱 Ultra High Quality Scanner</strong><ul style="margin:10px 0;padding-left:20px;font-size:13px;"><li>Maximum resolution + autofocus</li><li>Continuous focus (like Samsung camera)</li><li>Best for tiny QR codes</li><li><b>Use on mobile for best results</b></li></ul></div>'
                }
            ],
            primary_action_label: __('Start Camera'),
            primary_action(values) {
                if (values.item_code) {
                    item_dialog.hide();
                    _launchScanner(frm, values.item_code, config);
                }
            }
        });
        item_dialog.show();
    }

    function _launchScanner(frm, item_code, config) {
        let scanned_serials = new Set();
        let codeReader = null;
        let last_scan = '';
        let last_scan_time = 0;
        let currentStream = null;

        const scanner_dialog = new frappe.ui.Dialog({
            title: '📷 Scanning: ' + item_code,
            fields: [
                { fieldname: 'camera_view', fieldtype: 'HTML' },
                { fieldname: 'controls', fieldtype: 'HTML' },
                { fieldname: 'status', fieldtype: 'HTML' },
                { fieldname: 'results', fieldtype: 'HTML' }
            ],
            size: 'large',
            primary_action_label: __('Finish & Add (0)'),
            primary_action() { _finishScanning(); },
            secondary_action_label: __('Cancel'),
            secondary_action() { _stopScanner(); scanner_dialog.hide(); }
        });

        const original_hide = scanner_dialog.hide;
        scanner_dialog.hide = function() {
            _stopScanner();
            original_hide.call(scanner_dialog);
        };

        function _initScanner() {
            scanner_dialog.fields_dict.camera_view.$wrapper.html(`
                <div style="position:relative;background:#000;border-radius:8px;overflow:hidden;">
                    <video id="ultra-video" autoplay playsinline style="width:100%;max-height:70vh;display:block;object-fit:cover;"></video>

                    <div style="position:absolute;top:50%;left:50%;transform:translate(-50%,-50%);width:80%;max-width:400px;height:400px;border:4px solid #2196f3;box-shadow:0 0 0 9999px rgba(0,0,0,0.7);pointer-events:none;">
                        <div style="position:absolute;top:-6px;left:-6px;width:60px;height:60px;border-top:8px solid #2196f3;border-left:8px solid #2196f3;"></div>
                        <div style="position:absolute;top:-6px;right:-6px;width:60px;height:60px;border-top:8px solid #2196f3;border-right:8px solid #2196f3;"></div>
                        <div style="position:absolute;bottom:-6px;left:-6px;width:60px;height:60px;border-bottom:8px solid #2196f3;border-left:8px solid #2196f3;"></div>
                        <div style="position:absolute;bottom:-6px;right:-6px;width:60px;height:60px;border-bottom:8px solid #2196f3;border-right:8px solid #2196f3;"></div>
                        <div style="position:absolute;width:100%;height:4px;background:linear-gradient(90deg,transparent,#2196f3,transparent);animation:scan 1.5s ease-in-out infinite;"></div>
                    </div>
                </div>
                <style>@keyframes scan{0%,100%{top:0;opacity:.9}50%{top:100%;opacity:1}}</style>
            `);

            scanner_dialog.fields_dict.controls.$wrapper.html(`
                <div style="padding:15px;background:#f8f9fa;border-radius:8px;margin:15px 0;">
                    <div style="display:flex;justify-content:center;gap:10px;flex-wrap:wrap;">
                        <button id="ultra-torch" class="btn btn-sm btn-warning" style="display:none;">💡 Flash Off</button>
                        <button id="ultra-refocus" class="btn btn-sm btn-info">🎯 Re-focus</button>
                        <button id="ultra-manual" class="btn btn-sm btn-default">⌨️ Type Serial</button>
                    </div>
                    <div style="margin-top:10px;text-align:center;">
                        <span id="camera-info" style="font-size:11px;color:#666;"></span>
                    </div>
                </div>
            `);

            _updateStatus('📷 Requesting maximum quality camera...', 'blue');
            _updateResults();

            _loadZXing().then(() => _startUltraCamera()).catch(err => {
                console.error('Failed to load:', err);
                _updateStatus('❌ Failed to load scanner', 'red');
            });
        }

        function _loadZXing() {
            return new Promise((resolve, reject) => {
                if (window.ZXing && window.ZXing.BrowserMultiFormatReader) {
                    resolve();
                    return;
                }
                const script = document.createElement('script');
                script.src = 'https://unpkg.com/@zxing/library@latest/umd/index.min.js';
                script.onload = resolve;
                script.onerror = reject;
                document.head.appendChild(script);
            });
        }

        async function _startUltraCamera() {
            try {
                // Get all video devices
                const devices = await navigator.mediaDevices.enumerateDevices();
                const videoDevices = devices.filter(device => device.kind === 'videoinput');

                console.log('Available cameras:', videoDevices.length);
                videoDevices.forEach((device, i) => {
                    console.log(`Camera ${i + 1}:`, device.label);
                });

                // Find back camera
                let selectedDevice = videoDevices[0];
                for (let device of videoDevices) {
                    const label = device.label.toLowerCase();
                    if (label.includes('back') || label.includes('rear') || label.includes('environment')) {
                        selectedDevice = device;
                        console.log('Selected back camera:', device.label);
                        break;
                    }
                }

                // ULTIMATE CONSTRAINTS - Request absolute maximum quality
                const constraints = {
                    video: {
                        deviceId: selectedDevice.deviceId ? { exact: selectedDevice.deviceId } : undefined,

                        // Resolution - Request 4K
                        width: { ideal: 3840, min: 1920 },
                        height: { ideal: 2160, min: 1080 },

                        // Focus - CRITICAL for tiny QR codes
                        focusMode: { ideal: 'continuous' },

                        // Advanced focus settings
                        advanced: [
                            { focusMode: 'continuous' },
                            { focusDistance: { ideal: 0.1 } }, // Close focus
                            { zoom: { ideal: 1.5 } } // Slight zoom
                        ],

                        // Frame rate
                        frameRate: { ideal: 60, min: 30 },

                        // Aspect ratio
                        aspectRatio: { ideal: 16/9 },

                        // Face toward environment
                        facingMode: { exact: 'environment' }
                    },
                    audio: false
                };

                console.log('Requesting camera with constraints:', constraints);

                // Request stream
                currentStream = await navigator.mediaDevices.getUserMedia(constraints);

                const video = document.getElementById('ultra-video');
                if (!video) {
                    throw new Error('Video element not found');
                }

                video.srcObject = currentStream;

                // Get actual capabilities and settings
                const track = currentStream.getVideoTracks()[0];
                const capabilities = track.getCapabilities();
                const settings = track.getSettings();

                console.log('Camera capabilities:', capabilities);
                console.log('Current settings:', settings);

                // Display camera info
                const infoEl = document.getElementById('camera-info');
                if (infoEl) {
                    infoEl.textContent = `Resolution: ${settings.width}x${settings.height} | Focus: ${settings.focusMode || 'auto'}`;
                }

                // Apply advanced focus if available
                if (capabilities.focusMode && capabilities.focusMode.includes('continuous')) {
                    try {
                        await track.applyConstraints({
                            advanced: [{ focusMode: 'continuous' }]
                        });
                        console.log('Continuous focus enabled');
                    } catch(e) {
                        console.log('Could not enable continuous focus:', e);
                    }
                }

                // Setup torch/flash
                if (capabilities.torch) {
                    const torchBtn = document.getElementById('ultra-torch');
                    torchBtn.style.display = 'inline-block';

                    let torchOn = false;
                    torchBtn.onclick = async () => {
                        try {
                            torchOn = !torchOn;
                            await track.applyConstraints({ advanced: [{ torch: torchOn }] });
                            torchBtn.textContent = torchOn ? '💡 Flash On' : '💡 Flash Off';
                            torchBtn.className = torchOn ? 'btn btn-sm btn-warning' : 'btn btn-sm btn-secondary';
                        } catch(e) {
                            console.error('Flash error:', e);
                        }
                    };
                }

                // Manual re-focus button
                document.getElementById('ultra-refocus').onclick = async () => {
                    try {
                        // Toggle focus mode to force refocus
                        await track.applyConstraints({
                            advanced: [{ focusMode: 'manual' }]
                        });
                        setTimeout(async () => {
                            await track.applyConstraints({
                                advanced: [{ focusMode: 'continuous' }]
                            });
                        }, 100);
                        frappe.show_alert('🎯 Re-focusing...', 2);
                    } catch(e) {
                        console.log('Re-focus not supported');
                    }
                };

                // Manual input
                document.getElementById('ultra-manual').onclick = () => {
                    const input_dialog = new frappe.ui.Dialog({
                        title: __('Enter Serial Number'),
                        fields: [{ fieldname: 'serial_no', label: __('Serial Number'), fieldtype: 'Data', reqd: 1 }],
                        primary_action_label: __('Add'),
                        primary_action(values) {
                            if (values.serial_no) {
                                _handleScan(values.serial_no);
                                input_dialog.hide();
                            }
                        }
                    });
                    input_dialog.show();
                };

                // Wait for video to be ready
                await new Promise((resolve) => {
                    video.onloadedmetadata = () => {
                        video.play();
                        resolve();
                    };
                });

                // Start ZXing scanner
                _startZXingScanner(video, selectedDevice.deviceId);

                _updateStatus('🟢 Ultra quality camera active!', 'green');

            } catch(err) {
                console.error('Camera error:', err);
                _updateStatus('❌ Camera error: ' + err.message, 'red');

                frappe.msgprint({
                    title: 'Camera Error',
                    message: `
                        <div style="line-height:1.6;">
                            <p><b>Could not access camera:</b> ${err.message}</p>
                            <p><b>Tips:</b></p>
                            <ul>
                                <li>Allow camera permissions</li>
                                <li>Use HTTPS (not HTTP)</li>
                                <li>Try mobile device (better camera)</li>
                                <li>Close other apps using camera</li>
                            </ul>
                        </div>
                    `,
                    indicator: 'red'
                });
            }
        }

        function _startZXingScanner(video, deviceId) {
            try {
                codeReader = new ZXing.BrowserMultiFormatReader();

                // Configure hints for better detection
                const hints = new Map();
                hints.set(ZXing.DecodeHintType.TRY_HARDER, true);
                hints.set(ZXing.DecodeHintType.POSSIBLE_FORMATS, [
                    ZXing.BarcodeFormat.QR_CODE,
                    ZXing.BarcodeFormat.CODE_128,
                    ZXing.BarcodeFormat.CODE_39,
                    ZXing.BarcodeFormat.EAN_13,
                    ZXing.BarcodeFormat.EAN_8
                ]);

                codeReader.hints = hints;
                codeReader.timeBetweenDecodingAttempts = 100; // Scan every 100ms

                // Start continuous decoding
                codeReader.decodeFromVideoDevice(
                    deviceId,
                    video,
                    (result, err) => {
                        if (result) {
                            _handleScan(result.text);
                        }
                        // Ignore NotFoundException (normal when no code in frame)
                        if (err && !(err instanceof ZXing.NotFoundException)) {
                            console.error('Decode error:', err);
                        }
                    }
                );

                console.log('ZXing scanner started');

            } catch(e) {
                console.error('Scanner start error:', e);
                _updateStatus('❌ Scanner error', 'red');
            }
        }

        function _handleScan(code) {
            const serial = code.trim();
            if (!serial) return;

            const now = Date.now();
            if (serial === last_scan && now - last_scan_time < 2000) return;

            last_scan = serial;
            last_scan_time = now;

            if (scanned_serials.has(serial)) {
                _updateStatus('⚠️ Duplicate: ' + serial, 'orange');
                _playBeep(400, 0.2);
                return;
            }

            scanned_serials.add(serial);
            _updateStatus('✅ Scanned: ' + serial, 'green');
            _updateResults();
            _playBeep(880, 0.1);
            scanner_dialog.set_primary_action_label(__('Finish & Add ({0})', [scanned_serials.size]));
        }

        function _updateStatus(msg, color) {
            const colors = {
                'green': { bg: '#e8f5e9', border: '#4caf50' },
                'orange': { bg: '#fff3cd', border: '#ff9800' },
                'red': { bg: '#ffebee', border: '#f44336' },
                'blue': { bg: '#e3f2fd', border: '#2196f3' }
            };
            const c = colors[color] || colors.blue;
            scanner_dialog.fields_dict.status.$wrapper.html('<div style="padding:12px;margin:10px 0;background:' + c.bg + ';border-left:4px solid ' + c.border + ';border-radius:4px;font-weight:600;font-size:14px;">' + msg + '</div>');
        }

        function _updateResults() {
            const list = Array.from(scanned_serials);
            const wrapper = scanner_dialog.fields_dict.results.$wrapper;

            if (list.length === 0) {
                wrapper.html('<div style="padding:20px;text-align:center;color:#999;background:#f5f5f5;border-radius:4px;margin:10px 0;">No serials scanned yet - Point camera at QR code</div>');
                return;
            }

            const html = '<div style="margin:10px 0;padding:15px;background:#e8f5e9;border-radius:6px;border:2px solid #4caf50;"><div style="margin-bottom:10px;"><strong style="font-size:18px;">✅ Total: ' + list.length + '</strong></div><div style="max-height:200px;overflow-y:auto;background:white;padding:10px;border-radius:4px;">' +
                list.slice(-15).reverse().map((s, i) => '<div style="padding:8px;margin:4px 0;background:#f8f9fa;border-radius:4px;border-left:3px solid #4caf50;"><strong>#' + (list.length - i) + '</strong> ' + frappe.utils.escape_html(s) + '</div>').join('') +
                (list.length > 15 ? '<div style="padding:8px;color:#666;text-align:center;">... and ' + (list.length - 15) + ' more</div>' : '') +
                '</div></div>';
            wrapper.html(html);
        }

        function _playBeep(freq, duration) {
            try {
                const AudioContext = window.AudioContext || window.webkitAudioContext;
                const ctx = new AudioContext();
                const osc = ctx.createOscillator();
                const gain = ctx.createGain();
                osc.connect(gain);
                gain.connect(ctx.destination);
                osc.frequency.value = freq;
                osc.type = 'sine';
                gain.gain.setValueAtTime(0.3, ctx.currentTime);
                gain.gain.exponentialRampToValueAtTime(0.01, ctx.currentTime + duration);
                osc.start(ctx.currentTime);
                osc.stop(ctx.currentTime + duration);
            } catch(e) {}
        }

        function _stopScanner() {
            if (codeReader) {
                try {
                    codeReader.reset();
                } catch(e) {}
            }

            if (currentStream) {
                currentStream.getTracks().forEach(track => track.stop());
                currentStream = null;
            }
        }

        function _finishScanning() {
            if (scanned_serials.size === 0) {
                frappe.msgprint(__('No serials scanned.'));
                return;
            }

            _stopScanner();
            scanner_dialog.hide();

            const serial_list = Array.from(scanned_serials);
            let existing_in_doc = [];

            (frm.doc[config.items_table] || []).forEach(row => {
                if (row[config.serial_field]) {
                    existing_in_doc.push(...row[config.serial_field].split(/\\r?\\n/).map(s => s.trim()));
                }
            });

            const candidates = serial_list.filter(s => !existing_in_doc.includes(s));
            if (candidates.length === 0) {
                frappe.msgprint(__('All scanned serials already in document.'));
                return;
            }

            frappe.call({
                method: 'frappe.client.get_list',
                args: {
                    doctype: 'Serial No',
                    filters: [['name', 'in', candidates]],
                    fields: ['name']
                },
                callback(r) {
                    const already_exists = (r.message || []).map(d => d.name);
                    const new_serials = candidates.filter(s => !already_exists.includes(s));

                    if (already_exists.length) {
                        frappe.show_alert({
                            message: __('{0} serial(s) exist, will be skipped', [already_exists.length]),
                            indicator: 'orange'
                        }, 5);
                    }

                    if (!new_serials.length) {
                        frappe.msgprint(__('All serials already exist in system.'));
                        return;
                    }

                    let row = frm.doc[config.items_table].find(i => i[config.item_field] === item_code);

                    if (!row) {
                        const new_row = {};
                        new_row[config.item_field] = item_code;
                        new_row[config.qty_field] = new_serials.length;
                        new_row[config.serial_field] = new_serials.join('\\n');
                        row = frm.add_child(config.items_table, new_row);
                    } else {
                        const existing = row[config.serial_field] ?
                            row[config.serial_field].split(/\\r?\\n/).map(s => s.trim()) : [];
                        const combined = [...existing, ...new_serials];
                        row[config.qty_field] = combined.length;
                        row[config.serial_field] = combined.join('\\n');
                    }

                    frm.refresh_field(config.items_table);
                    frm.dirty();

                    frappe.show_alert({
                        message: __('✅ Added {0} serial(s) to {1}', [new_serials.length, item_code]),
                        indicator: 'green'
                    }, 5);

                    if (config.onComplete) {
                        config.onComplete(new_serials, item_code);
                    }
                }
            });
        }

        scanner_dialog.show();
        setTimeout(() => { _initScanner(); }, 300);
    }

    console.log('QR Scanner v4.0.0 (Ultra Quality) loaded');

})();
"""

    return scanner_lib_code
