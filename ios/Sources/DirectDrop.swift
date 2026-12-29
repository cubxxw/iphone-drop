import SwiftUI
import UIKit
import ImageIO

@main
struct DirectDrop: App {
    var body: some Scene {
        WindowGroup { Host().ignoresSafeArea() }
    }
}

struct Host: UIViewControllerRepresentable {
    func makeUIViewController(context: Context) -> UIViewController {
        UINavigationController(rootViewController: Inbox(style: .insetGrouped))
    }
    func updateUIViewController(_ uiViewController: UIViewController, context: Context) {}
}

final class Inbox: UITableViewController {
    private let documents = URL.documentsDirectory
    private let thumbnails = NSCache<NSURL, UIImage>()
    private var files: [URL] = []
    private var started = false
    private var batch = ""
    private var request = ""
    private var initialReceiptWritten = false
    private let formats = Set(["png","jpg","jpeg","heic","gif","mov","mp4","pdf"])
    private lazy var shareButton = UIBarButtonItem(title: "分享全部", style: .plain,
                                                  target: self, action: #selector(shareAll))
    private let note = UILabel()

    override func viewDidLoad() {
        super.viewDidLoad()
        title = "直送"
        navigationController?.navigationBar.prefersLargeTitles = true
        shareButton.accessibilityIdentifier = "share.all"
        shareButton.isEnabled = false
        navigationItem.rightBarButtonItem = shareButton
        tableView.rowHeight = 78
        tableView.separatorInset.left = 86
        note.font = .preferredFont(forTextStyle: .subheadline)
        note.textColor = .secondaryLabel
        note.textAlignment = .center
        note.numberOfLines = 0
        note.frame.size.height = 54
        note.accessibilityIdentifier = "drop.status"
        tableView.tableHeaderView = note
        note.text = "在 Mac 上运行 iphone-drop send 传入文件"
    }

    override func viewDidAppear(_ animated: Bool) {
        super.viewDidAppear(animated)
        guard !started else { return }
        started = true
        let args = ProcessInfo.processInfo.arguments
        guard let i = args.firstIndex(of: "--set"), args.indices.contains(i + 3),
              let id = UUID(uuidString: args[i + 1]),
              let operation = UUID(uuidString: args[i + 3]) else { return }
        request = operation.uuidString.lowercased()
        batch = id.uuidString.lowercased()
        let folder = documents.appending(path: batch, directoryHint: .isDirectory)
        let choice = args[i + 2]
        do {
            if choice == "discard" {
                try FileManager.default.removeItem(at: folder)
                report("discarded", [], "已清除此批文件")
                return
            }
            files = try FileManager.default.contentsOfDirectory(
                at: folder, includingPropertiesForKeys: [.isRegularFileKey, .isSymbolicLinkKey]
            ).filter { url in
                let flags = try? url.resourceValues(forKeys: [.isRegularFileKey, .isSymbolicLinkKey])
                return flags?.isRegularFile == true && flags?.isSymbolicLink != true
                    && formats.contains(url.pathExtension.lowercased())
            }.sorted { $0.lastPathComponent.compare($1.lastPathComponent,options:.numeric) == .orderedAscending }
            guard !files.isEmpty else { report("empty", [], "这一批没有可分享的文件"); return }
            // 缺件时不能把后一项当成前一项分享。
            guard files.enumerated().allSatisfy({ offset, file in
                file.deletingPathExtension().lastPathComponent == String(format: "%04d", offset + 1)
            }) else { report("incomplete", [], "编号不连续，请检查文件"); return }
            tableView.reloadData()
            shareButton.isEnabled = true
            note.text = "已收到 \(files.count) 个文件，轻点单项分享"
            if choice == "all" { shareAll() }
            else if choice == "list" { report("ready", files, note.text ?? "") }
            else {
                let parts = choice.split(separator: ",", omittingEmptySubsequences: false)
                let numbers = parts.compactMap { Int($0) }
                guard !numbers.isEmpty, numbers.map(String.init).joined(separator: ",") == choice,
                      Set(numbers).count == numbers.count,
                      numbers.allSatisfy({ $0 > 0 && $0 <= files.count }) else {
                    report("invalid_index", [], "检查序号是否重复或越界")
                    return
                }
                share(numbers.map { files[$0 - 1] })
            }
        } catch { report("unavailable", [], "这批文件不可用，请检查批次编号") }
    }

    private func report(_ state: String, _ urls: [URL], _ text: String) {
        note.text = text
        note.accessibilityValue = state
        let receipt: [String:Any] = [
            "state": state, "batch": batch, "request": request, "total": files.count,
            "time": Date().timeIntervalSince1970, "selected": urls.map(\.lastPathComponent),
            "bytes": urls.map { (try? $0.resourceValues(forKeys:[.fileSizeKey]).fileSize) ?? 0 }
        ]
        do {
            let data = try JSONSerialization.data(withJSONObject: receipt)
            // 一次启动只保存一份初始结果。手动分享和收起面板只更新即时状态。
            if !initialReceiptWritten && state != "discarded" && state != "unavailable" {
                let folder = documents.appending(path: batch, directoryHint: .isDirectory)
                let record = folder.appending(path: request + ".json")
                try data.write(to: record, options: .withoutOverwriting)
                initialReceiptWritten = true
            }
            try data.write(to: documents.appending(path: "receipt.json"), options: .atomic)
        } catch { note.text = "回执写入失败" }
    }

    @objc private func shareAll() { share(files) }

    private func share(_ urls: [URL]) {
        guard !urls.isEmpty, presentedViewController == nil else { return }
        let panel = UIActivityViewController(activityItems: urls, applicationActivities: nil)
        panel.popoverPresentationController?.sourceView = note
        panel.completionWithItemsHandler = { [weak self] _, done, _, error in
            let state = error != nil ? "failed" : done ? "activity_finished" : "dismissed"
            let label = error != nil ? "分享失败" : done ? "分享操作已结束，请在目标应用确认" : "已收起分享面板"
            self?.report(state, urls, label)
        }
        let order = urls.prefix(4).compactMap { url in
            Int(url.deletingPathExtension().lastPathComponent).map { String(format: "%02d", $0) }
        }.joined(separator: " → ")
        let summary = urls.count > 4 ? "\(order) … 共 \(urls.count) 项" : order
        present(panel, animated: true) { [weak self] in
            self?.report("presented", urls, "分享顺序   " + summary)
        }
    }

    private func thumbnail(_ file: URL) -> UIImage? {
        if let image = thumbnails.object(forKey: file as NSURL) { return image }
        let options: [CFString:Any] = [kCGImageSourceCreateThumbnailFromImageAlways: true,
                                     kCGImageSourceCreateThumbnailWithTransform: true,
                                     kCGImageSourceThumbnailMaxPixelSize: 192]
        guard let source = CGImageSourceCreateWithURL(file as CFURL, nil),
              let thumb = CGImageSourceCreateThumbnailAtIndex(source, 0, options as CFDictionary) else {
            return UIImage(systemName: ["mov","mp4"].contains(file.pathExtension) ? "film" : "doc")
        }
        let image = UIImage(cgImage: thumb)
        thumbnails.setObject(image, forKey: file as NSURL)
        return image
    }

    override func tableView(_ tableView: UITableView, numberOfRowsInSection section: Int) -> Int { files.count }
    override func tableView(_ tableView: UITableView, cellForRowAt indexPath: IndexPath) -> UITableViewCell {
        let cell = tableView.dequeueReusableCell(withIdentifier: "file") ?? UITableViewCell(style:.subtitle, reuseIdentifier:"file")
        let file = files[indexPath.row]
        var style = cell.defaultContentConfiguration()
        style.image = thumbnail(file)
        style.imageProperties.maximumSize = CGSize(width: 54, height: 60)
        style.imageProperties.cornerRadius = 7
        style.text = String(format: "第 %02d 项",indexPath.row + 1)
        style.textProperties.font = .preferredFont(forTextStyle:.headline)
        let bytes = (try? file.resourceValues(forKeys:[.fileSizeKey]).fileSize) ?? 0
        style.secondaryText = file.pathExtension.uppercased() + "   " +
            ByteCountFormatter.string(fromByteCount: Int64(bytes), countStyle:.file)
        style.secondaryTextProperties.color = .secondaryLabel
        cell.contentConfiguration = style
        cell.accessoryView = UIImageView(image: UIImage(systemName: "square.and.arrow.up"))
        cell.accessibilityIdentifier = "share.\(indexPath.row + 1)"
        return cell
    }
    override func tableView(_ tableView: UITableView, didSelectRowAt indexPath: IndexPath) {
        tableView.deselectRow(at:indexPath,animated:false)
        share([files[indexPath.row]])
    }
}
