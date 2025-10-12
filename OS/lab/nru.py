import matplotlib.pyplot as plt
import numpy as np


def nru_page_replacement():
    n_pages = int(input("Enter number of pages to be referenced: "))
    page_sequence = []
    print("Enter page sequence:")
    for i in range(n_pages):
        page = int(input(f"Page {i+1}: "))
        page_sequence.append(page)

    n_frames = int(input("Enter number of frames: "))

    frames = [-1] * n_frames  # -1 indicates empty frame
    reference_bits = [0] * n_frames  # Reference bits for each frame
    modify_bits = [0] * n_frames  # Modify bits for each frame
    page_faults = 0
    frame_history = []
    fault_status = []
    ref_bit_history = []
    mod_bit_history = []
    fault_frame_index = []  # Track which frame had the page fault

    # Get initial reference and modify bit status if frames are pre-loaded
    print("\nEnter initial bit status for frames (if any are pre-loaded):")
    for i in range(n_frames):
        if frames[i] != -1:
            ref_bit = int(input(f"Reference bit for frame {i+1} (0 or 1): "))
            mod_bit = int(input(f"Modify bit for frame {i+1} (0 or 1): "))
            reference_bits[i] = ref_bit
            modify_bits[i] = mod_bit

    # Ask if pages will be modified (for simulation)
    modify_pages = set()
    modify_input = input("\nWill any pages be modified? (y/n): ").lower()
    if modify_input == "y":
        mod_pages_str = input(
            "Enter page numbers that will be modified (space separated): "
        )
        if mod_pages_str.strip():
            modify_pages = set(map(int, mod_pages_str.split()))

    for page in page_sequence:
        # Check if page is already in frame
        if page in frames:
            # Set reference bit to 1 for the found page
            page_index = frames.index(page)
            reference_bits[page_index] = 1
            # Set modify bit if this page is in modify list
            if page in modify_pages:
                modify_bits[page_index] = 1
            frame_history.append(frames.copy())
            fault_status.append(False)
            ref_bit_history.append(reference_bits.copy())
            mod_bit_history.append(modify_bits.copy())
            fault_frame_index.append(-1)  # No fault
        else:
            page_faults += 1
            fault_status.append(True)

            # If there's an empty frame
            if -1 in frames:
                empty_index = frames.index(-1)
                frames[empty_index] = page
                reference_bits[empty_index] = 1
                modify_bits[empty_index] = 1 if page in modify_pages else 0
                fault_frame_index.append(empty_index)
            else:
                # Find victim using NRU algorithm
                # Class 0: R=0, M=0 (not referenced, not modified)
                # Class 1: R=0, M=1 (not referenced, modified)
                # Class 2: R=1, M=0 (referenced, not modified)
                # Class 3: R=1, M=1 (referenced, modified)

                victim_index = find_nru_victim(reference_bits, modify_bits, n_frames)
                frames[victim_index] = page
                reference_bits[victim_index] = 1
                modify_bits[victim_index] = 1 if page in modify_pages else 0
                fault_frame_index.append(victim_index)

            frame_history.append(frames.copy())
            ref_bit_history.append(reference_bits.copy())
            mod_bit_history.append(modify_bits.copy())

    return (
        page_sequence,
        frame_history,
        fault_status,
        page_faults,
        n_frames,
        ref_bit_history,
        mod_bit_history,
        fault_frame_index,
    )


def find_nru_victim(reference_bits, modify_bits, n_frames):
    # NRU classes (lower class number = higher priority for replacement)
    classes = [[] for _ in range(4)]

    for i in range(n_frames):
        r, m = reference_bits[i], modify_bits[i]
        if r == 0 and m == 0:
            classes[0].append(i)  # Class 0: not referenced, not modified
        elif r == 0 and m == 1:
            classes[1].append(i)  # Class 1: not referenced, modified
        elif r == 1 and m == 0:
            classes[2].append(i)  # Class 2: referenced, not modified
        else:  # r == 1 and m == 1
            classes[3].append(i)  # Class 3: referenced, modified

    # Choose victim from the lowest non-empty class
    for class_list in classes:
        if class_list:
            return class_list[0]  # Return first page from lowest class

    return 0  # Fallback (should not happen)


def display_graphical_representation(
    page_sequence,
    frame_history,
    fault_status,
    page_faults,
    n_frames,
    ref_bit_history,
    mod_bit_history,
    fault_frame_index,
):
    print("\nNRU (Not Recently Used) Page Replacement Algorithm")
    print("=" * 80)

    # Text representation
    print(f"{'Page':<6}", end="")
    for i in range(n_frames):
        print(f"F{i+1}:<4", end="")
    print("  ", end="")
    for i in range(n_frames):
        print(f"R{i+1}:<3", end="")
    print("  ", end="")
    for i in range(n_frames):
        print(f"M{i+1}:<3", end="")
    print("  Fault")
    print("-" * (6 + n_frames * 10 + n_frames * 4 + n_frames * 4 + 8))

    for i, (page, frames, is_fault, ref_bits, mod_bits) in enumerate(
        zip(
            page_sequence, frame_history, fault_status, ref_bit_history, mod_bit_history
        )
    ):
        print(f"{page:<6}", end="")
        for frame in frames:
            if frame == -1:
                print(f"{'--':<6}", end="")
            else:
                print(f"{frame:<6}", end="")
        print("  ", end="")
        for ref_bit in ref_bits:
            print(f"{ref_bit:<4}", end="")
        print("  ", end="")
        for mod_bit in mod_bits:
            print(f"{mod_bit:<4}", end="")
        print(f"  {'Yes' if is_fault else 'No'}")

    print(f"\nTotal Page Faults: {page_faults}")
    print(f"Page Fault Rate: {page_faults/len(page_sequence)*100:.2f}%")

    print("\nNRU Classes:")
    print("Class 0 (R=0, M=0): Not referenced, not modified - HIGHEST PRIORITY")
    print("Class 1 (R=0, M=1): Not referenced, modified")
    print("Class 2 (R=1, M=0): Referenced, not modified")
    print("Class 3 (R=1, M=1): Referenced, modified - LOWEST PRIORITY")

    # Graphical representation using matplotlib
    fig, (ax1, ax2, ax3) = plt.subplots(3, 1, figsize=(14, 10))

    # Create a matrix for frame visualization
    matrix = np.full((n_frames, len(page_sequence)), -1)
    for i, frames in enumerate(frame_history):
        for j, frame in enumerate(frames):
            if frame != -1:
                matrix[j][i] = frame

    # Create color map
    unique_pages = list(set(page_sequence))
    colors = plt.cm.Set3(np.linspace(0, 1, len(unique_pages)))
    color_map = {page: colors[i] for i, page in enumerate(unique_pages)}
    color_map[-1] = "white"  # Empty frames

    # Plot the frames
    for i in range(n_frames):
        for j in range(len(page_sequence)):
            page_val = matrix[i][j]
            color = color_map[page_val] if page_val != -1 else "lightgray"

            # Check if this specific cell had a page fault
            is_fault_cell = fault_status[j] and fault_frame_index[j] == i
            edge_color = "red" if is_fault_cell else "black"
            edge_width = 3 if is_fault_cell else 1

            rect = plt.Rectangle(
                (j, n_frames - i - 1),
                1,
                1,
                facecolor=color,
                edgecolor=edge_color,
                linewidth=edge_width,
            )
            ax1.add_patch(rect)
            if page_val != -1:
                ax1.text(
                    j + 0.5,
                    n_frames - i - 0.5,
                    str(page_val),
                    ha="center",
                    va="center",
                    fontweight="bold",
                )

    # Mark page faults

    ax1.set_xlim(0, len(page_sequence))
    ax1.set_ylim(0, n_frames)
    ax1.set_xlabel("Page Reference Sequence")
    ax1.set_ylabel("Frame Number")
    ax1.set_title(f"NRU Page Replacement - Frame Status")

    # Add page sequence labels
    ax1.set_xticks(np.arange(len(page_sequence)) + 0.5)
    ax1.set_xticklabels(page_sequence)
    ax1.set_yticks(np.arange(n_frames) + 0.5)
    ax1.set_yticklabels([f"Frame {n_frames-i}" for i in range(n_frames)])

    # Plot reference bits
    ref_matrix = np.array(ref_bit_history).T
    for i in range(n_frames):
        for j in range(len(page_sequence)):
            ref_bit = ref_matrix[i][j]
            color = "lightgreen" if ref_bit == 1 else "lightcoral"
            rect = plt.Rectangle(
                (j, n_frames - i - 1),
                1,
                1,
                facecolor=color,
                edgecolor="black",
                linewidth=1,
            )
            ax2.add_patch(rect)
            ax2.text(
                j + 0.5,
                n_frames - i - 0.5,
                str(ref_bit),
                ha="center",
                va="center",
                fontweight="bold",
            )

    ax2.set_xlim(0, len(page_sequence))
    ax2.set_ylim(0, n_frames)
    ax2.set_xlabel("Page Reference Sequence")
    ax2.set_ylabel("Frame Number")
    ax2.set_title("Reference Bits (Green=1, Red=0)")

    # Add page sequence labels
    ax2.set_xticks(np.arange(len(page_sequence)) + 0.5)
    ax2.set_xticklabels(page_sequence)
    ax2.set_yticks(np.arange(n_frames) + 0.5)
    ax2.set_yticklabels([f"Frame {n_frames-i}" for i in range(n_frames)])

    # Plot modify bits
    mod_matrix = np.array(mod_bit_history).T
    for i in range(n_frames):
        for j in range(len(page_sequence)):
            mod_bit = mod_matrix[i][j]
            color = "lightblue" if mod_bit == 1 else "lightyellow"
            rect = plt.Rectangle(
                (j, n_frames - i - 1),
                1,
                1,
                facecolor=color,
                edgecolor="black",
                linewidth=1,
            )
            ax3.add_patch(rect)
            ax3.text(
                j + 0.5,
                n_frames - i - 0.5,
                str(mod_bit),
                ha="center",
                va="center",
                fontweight="bold",
            )

    ax3.set_xlim(0, len(page_sequence))
    ax3.set_ylim(0, n_frames)
    ax3.set_xlabel("Page Reference Sequence")
    ax3.set_ylabel("Frame Number")
    ax3.set_title(
        f"Modify Bits (Blue=1, Yellow=0)\nPage Faults: {page_faults}/{len(page_sequence)}"
    )

    # Add page sequence labels
    ax3.set_xticks(np.arange(len(page_sequence)) + 0.5)
    ax3.set_xticklabels(page_sequence)
    ax3.set_yticks(np.arange(n_frames) + 0.5)
    ax3.set_yticklabels([f"Frame {n_frames-i}" for i in range(n_frames)])

    # Add legend
    fault_patch = plt.Rectangle(
        (0, 0),
        1,
        1,
        facecolor="none",
        edgecolor="red",
        linewidth=3,
        label="Page Fault Cell",
    )
    ax1.legend(handles=[fault_patch], loc="upper right")

    plt.tight_layout()
    plt.show()


if __name__ == "__main__":
    (
        page_sequence,
        frame_history,
        fault_status,
        page_faults,
        n_frames,
        ref_bit_history,
        mod_bit_history,
        fault_frame_index,
    ) = nru_page_replacement()
    display_graphical_representation(
        page_sequence,
        frame_history,
        fault_status,
        page_faults,
        n_frames,
        ref_bit_history,
        mod_bit_history,
        fault_frame_index,
    )
